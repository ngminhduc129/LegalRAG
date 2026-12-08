import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from compare_substitute_dev import (  # noqa: E402
    CLAIM_STATUSES, aggregate, allocate, citation_scores, percentile, select, status_counts,
)


def prediction(index, outcome):
    return {"query_id": f"q{index:03d}", "outcome": outcome}


def test_allocate_largest_remainder():
    counts = {"answered": 70, "abstained": 13, "invalid_json": 12}
    assert allocate(counts, 10) == {"answered": 8, "abstained": 1, "invalid_json": 1}
    assert sum(allocate(counts, 10).values()) == 10


def test_allocate_never_exceeds_population():
    counts = {"answered": 1, "abstained": 1, "invalid_json": 1}
    assert sum(allocate(counts, 3).values()) == 3
    try:
        allocate(counts, 4)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected a ValueError")


def test_select_is_deterministic_and_stratified():
    rows = ([prediction(index, "answered") for index in range(10)]
            + [prediction(100 + index, "abstained") for index in range(5)]
            + [prediction(200 + index, "invalid_json") for index in range(5)])
    first, allocation = select(rows, 6, 42)
    second, _ = select(rows, 6, 42)
    assert [row["query_id"] for row in first] == [row["query_id"] for row in second]
    assert len({row["query_id"] for row in first}) == 6
    assert allocation == {"answered": 3, "abstained": 2, "invalid_json": 1}
    assert sum(row["outcome"] == "answered" for row in first) == 3


def test_percentile_small_sample():
    assert percentile([], 0.5) is None
    assert percentile([4], 0.95) == 4
    assert percentile([1, 2, 3, 4], 0.5) == 2
    assert percentile([1, 2, 3, 4], 0.95) == 4


def test_citation_scores():
    assert citation_scores(set(), set()) == (None, None, None)
    assert citation_scores({"a"}, {"b"}) == (0.0, 0.0, 0.0)
    assert citation_scores({"a", "b"}, {"b", "c"}) == (0.5, 0.5, 0.5)


def test_aggregate_macro_skips_undefined_pairs():
    selected = [{"query_id": "q1"}, {"query_id": "q2"}]
    audits = {
        "q1": {"outcome": "answered", "claims": []},
        "q2": {"outcome": "answered", "claims": [
            {"status": "automated_support", "chunk_id": "c2"}]},
    }
    records = [
        {"result": {"outcome": "answered"}, "audit": [], "latency_ms": 10.0, "attempts": 1},
        {"result": {"outcome": "answered"}, "audit": [
            {"status": "automated_support", "chunk_id": "c2"}], "latency_ms": 20.0, "attempts": 1},
    ]
    metrics = aggregate(selected, records, audits, "fake/model", "Qwen/Qwen2.5-7B-Instruct", 2)
    assert metrics["citations"]["undefined_queries"] == 1
    assert metrics["citations"]["defined_queries"] == 1
    assert metrics["citations"]["macro_f1"] == 1.0
    assert metrics["citations"]["micro_f1"] == 1.0


def test_status_counts_covers_all_statuses():
    audit = [{"status": "automated_support"}, {"status": "wrong_document"},
             {"status": "automated_support"}]
    counts = status_counts(audit)
    assert set(counts) == set(CLAIM_STATUSES)
    assert counts["automated_support"] == 2 and counts["wrong_document"] == 1
