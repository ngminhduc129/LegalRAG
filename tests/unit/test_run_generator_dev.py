import json
import sys
from pathlib import Path

from legal_rag.serving.api import GeneratorError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from run_generator_dev import (  # noqa: E402
    POLICY_NOTE,
    RequestBudget,
    call_generator,
    drop_technical_errors,
    reconcile_checkpoint,
    record_policy_note,
    technical_error_for,
)


def metadata(content='{"claims": []}', finish_reason="stop", model="example/model"):
    return {
        "content": content,
        "response_model": model,
        "response_id": "gen-1",
        "finish_reason": finish_reason,
        "usage": {"total_tokens": 10},
    }


class FakeClient:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def complete(self, _conversation):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def rate_limited(retry_after=None):
    return GeneratorError("generator_rate_limited", 429, http_status=429, retry_after=retry_after)


def test_budget_requires_positive_limit():
    try:
        RequestBudget(0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected a ValueError")


def test_budget_stops_before_extra_request():
    budget = RequestBudget(1)
    client = FakeClient([metadata()])
    assert call_generator(client, [], budget, sleep=lambda _: None)["stop"] is None
    result = call_generator(client, [], budget, sleep=lambda _: None)
    assert result["stop"] == "budget_exhausted" and result["attempts"] == 0
    assert client.calls == 1 and budget.used == 1


def test_rate_limit_honours_retry_after_and_recovers():
    budget = RequestBudget(5)
    sleeps, retries = [], []
    client = FakeClient([rate_limited(0), metadata()])
    result = call_generator(client, [], budget, sleep=sleeps.append, on_retry=retries.append)
    assert result["stop"] is None and result["attempts"] == 2
    assert sleeps == [0.0]
    assert retries[0]["code"] == "generator_rate_limited" and retries[0]["http_status"] == 429


def test_long_retry_after_stops_without_wasting_request():
    budget = RequestBudget(5)
    sleeps = []
    client = FakeClient([rate_limited(3600)])
    result = call_generator(client, [], budget, sleep=sleeps.append)
    assert result["stop"] == "rate_limited" and result["attempts"] == 1
    assert sleeps == [] and budget.used == 1
    assert result["error"].retry_after == 3600


def test_persistent_rate_limit_stops_batch():
    budget = RequestBudget(5)
    client = FakeClient([rate_limited(0), rate_limited(0)])
    result = call_generator(client, [], budget, sleep=lambda _: None)
    assert result["stop"] == "rate_limited" and result["attempts"] == 2
    assert client.calls == 2


def test_model_mismatch_stops_without_retry():
    budget = RequestBudget(5)
    sleeps = []
    error = GeneratorError("generator_model_mismatch", 502, http_status=200,
                           observed_model="other/model", expected_model="example/model")
    client = FakeClient([error])
    result = call_generator(client, [], budget, sleep=sleeps.append)
    assert result["stop"] == "model_mismatch" and result["attempts"] == 1
    assert sleeps == [] and client.calls == 1
    assert result["error"].observed_model == "other/model"
    assert result["error"].expected_model == "example/model"


def test_retryable_status_gives_up_after_three_attempts():
    budget = RequestBudget(5)
    sleeps = []
    error = GeneratorError("generator_invalid_response", 502, http_status=502)
    client = FakeClient([error, error, error])
    result = call_generator(client, [], budget, sleep=sleeps.append)
    assert result["stop"] == "error" and result["attempts"] == 3
    assert sleeps == [5.0, 10.0]


def test_non_retryable_code_stops_immediately():
    budget = RequestBudget(5)
    sleeps = []
    error = GeneratorError("generator_unconfigured", 503)
    client = FakeClient([error])
    result = call_generator(client, [], budget, sleep=sleeps.append)
    assert result["stop"] == "error" and result["attempts"] == 1 and sleeps == []


def test_technical_error_for_empty_and_truncated():
    assert technical_error_for(None) is None
    assert technical_error_for(metadata(content="", finish_reason="length")) == "empty_content"
    assert technical_error_for(metadata(content="   \n")) == "empty_content"
    assert technical_error_for(metadata(content="{}", finish_reason="length")) == "truncated"
    assert technical_error_for(metadata(content="{}", finish_reason="stop")) is None


def write_rows(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")


def test_reconcile_drops_orphan_prediction(tmp_path):
    write_rows(tmp_path / "dev/dev_predictions.jsonl",
               [{"query_id": "q1", "technical_error": None},
                {"query_id": "q3", "technical_error": None}])
    write_rows(tmp_path / "dev/dev_citation_audit.jsonl", [{"query_id": "q1", "claims": []}])
    summary = reconcile_checkpoint(tmp_path)
    assert summary == {"before": 2, "after": 1, "dropped": 1}
    predictions = [json.loads(line) for line in
                   (tmp_path / "dev/dev_predictions.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [row["query_id"] for row in predictions] == ["q1"]


def test_reconcile_orders_audits_to_match_predictions(tmp_path):
    write_rows(tmp_path / "dev/dev_predictions.jsonl",
               [{"query_id": "q1"}, {"query_id": "q2"}])
    write_rows(tmp_path / "dev/dev_citation_audit.jsonl",
               [{"query_id": "q2"}, {"query_id": "q1"}])
    reconcile_checkpoint(tmp_path)
    audits = [json.loads(line) for line in
              (tmp_path / "dev/dev_citation_audit.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [row["query_id"] for row in audits] == ["q1", "q2"]


def test_reconcile_noop_when_files_already_aligned(tmp_path):
    predictions = tmp_path / "dev/dev_predictions.jsonl"
    write_rows(predictions, [{"query_id": "q1"}])
    write_rows(tmp_path / "dev/dev_citation_audit.jsonl", [{"query_id": "q1"}])
    before = predictions.read_bytes()
    assert reconcile_checkpoint(tmp_path) == {"before": 1, "after": 1, "dropped": 0}
    assert predictions.read_bytes() == before


def test_drop_technical_errors_keeps_clean_rows(tmp_path):
    write_rows(tmp_path / "dev/dev_predictions.jsonl",
               [{"query_id": "q1", "technical_error": "empty_content"},
                {"query_id": "q2", "technical_error": None}])
    write_rows(tmp_path / "dev/dev_citation_audit.jsonl",
               [{"query_id": "q1", "claims": []}, {"query_id": "q2", "claims": []}])
    assert drop_technical_errors(tmp_path) == ["q1"]
    for name in ("dev_predictions.jsonl", "dev_citation_audit.jsonl"):
        rows = [json.loads(line) for line in
                (tmp_path / "dev" / name).read_text(encoding="utf-8").splitlines()]
        assert [row["query_id"] for row in rows] == ["q2"]


def test_policy_note_is_recorded_once(tmp_path):
    (tmp_path / "dev").mkdir(parents=True, exist_ok=True)
    log = (tmp_path / "dev/run.log").open("a", encoding="utf-8")
    try:
        assert record_policy_note(tmp_path, log) is True
        assert record_policy_note(tmp_path, log) is False
    finally:
        log.close()
    manifest = json.loads((tmp_path / "dev/manifest.json").read_text(encoding="utf-8"))
    assert manifest["notes"] == [POLICY_NOTE]
    assert manifest["rows_without_metadata"] == 50
    lines = (tmp_path / "dev/run.log").read_text(encoding="utf-8").splitlines()
    assert sum(json.loads(line)["event"] == "policy_note" for line in lines) == 1
