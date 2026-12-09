"""Run the configured generator over the frozen dev questions.

The run reuses the locked retrieval rankings, prompt, grounding rules and NLI
verifier. It never re-retrieves, never reads gold answers into the prompt and
never touches the test split. Output is checkpointed per query so a quota or
network failure can be resumed without repeating successful calls.
"""

import argparse
import json
import math
import os
import statistics
import time
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import httpx
from dotenv import load_dotenv

from legal_rag.serving.api import Generator, GeneratorError
from legal_rag.serving.grounding import messages, screen
from legal_rag.serving.profile import from_lock, read_profile
from legal_rag.serving.runtime import load_runtime

ROOT = Path(__file__).resolve().parents[1]
STRATA = ("answered", "abstained", "invalid_json")
CLAIM_STATUSES = ("automated_support", "quote_unverified", "wrong_document", "needs_review",
                  "automated_contradiction", "source_outside_context", "invalid_claim")
RETRYABLE_STATUS = {502, 503, 504}
NON_RETRYABLE_CODES = {"generator_unconfigured", "generator_model_mismatch",
                       "generator_wrong_revision", "generator_model_unavailable"}
MAX_ATTEMPTS = 3
MAX_RATE_LIMIT_ATTEMPTS = 2
MAX_RETRY_WAIT = 120.0
DEFAULT_REQUEST_BUDGET = 48
POLICY_NOTE = "50 dòng đầu không có metadata; chính sách lỗi thay đổi từ dòng 51"


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def append(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False) + "\n")


def log_event(stream, value):
    stream.write(json.dumps(value, ensure_ascii=False) + "\n")
    stream.flush()


def rewrite(path, records):
    """Replace a checkpoint file atomically so a crash cannot leave half a line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text("".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
                         encoding="utf-8")
    os.replace(temporary, path)


def percentile(values, fraction):
    if not values:
        return None
    data = sorted(values)
    return data[max(0, math.ceil(fraction * len(data)) - 1)]


def citation_scores(actual, expected):
    if not actual and not expected:
        return None, None, None
    true_positive = len(actual & expected)
    precision = true_positive / len(actual) if actual else 0.0
    recall = true_positive / len(expected) if expected else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def supported_chunks(audit):
    return {claim["chunk_id"] for claim in audit if claim["status"] == "automated_support"}


def status_counts(audit):
    counts = Counter(claim["status"] for claim in audit)
    return {name: counts.get(name, 0) for name in CLAIM_STATUSES}


def preflight(base_url, headers):
    if "openrouter.ai" not in base_url:
        return {}
    response = httpx.get(base_url.rstrip("/") + "/key", headers=headers, timeout=15)
    response.raise_for_status()
    return response.json()["data"].get("free_model_daily_requests") or {}


def quota_snapshot(base_url, headers):
    try:
        return preflight(base_url, headers)
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        return {}


class RequestBudget:
    """Cap generation requests so a single batch cannot exhaust the daily quota."""

    def __init__(self, limit):
        if limit <= 0:
            raise ValueError("Request budget must be positive")
        self.limit = limit
        self.used = 0

    @property
    def remaining(self):
        return max(0, self.limit - self.used)

    def take(self):
        if self.remaining <= 0:
            return False
        self.used += 1
        return True


def error_summary(exc):
    if exc is None:
        return None
    return {
        "code": exc.code,
        "status_code": exc.status_code,
        "http_status": exc.http_status,
        "retry_after": exc.retry_after,
        "observed_model": exc.observed_model,
        "expected_model": exc.expected_model,
    }


def call_generator(client, conversation, budget, sleep=time.sleep, on_retry=None):
    """Call the generator with retry policy and return content plus metadata.

    ``stop`` is ``None`` on success, otherwise one of ``budget_exhausted``,
    ``rate_limited``, ``model_mismatch`` or ``error``. Rate limits honour
    ``Retry-After`` only while it fits inside ``MAX_RETRY_WAIT``; a longer wait
    means the quota is gone for the day, so the batch stops cleanly.
    """
    attempts = 0
    while True:
        if not budget.take():
            return {"metadata": None, "error": None, "attempts": attempts, "stop": "budget_exhausted"}
        attempts += 1
        try:
            metadata = client.complete(conversation)
            return {"metadata": metadata, "error": None, "attempts": attempts, "stop": None}
        except GeneratorError as exc:
            if exc.code == "generator_model_mismatch":
                return {"metadata": None, "error": exc, "attempts": attempts, "stop": "model_mismatch"}
            if exc.code in NON_RETRYABLE_CODES:
                return {"metadata": None, "error": exc, "attempts": attempts, "stop": "error"}
            if exc.code == "generator_rate_limited":
                ready = exc.retry_after
                if attempts >= MAX_RATE_LIMIT_ATTEMPTS or (ready is not None and ready > MAX_RETRY_WAIT):
                    return {"metadata": None, "error": exc, "attempts": attempts, "stop": "rate_limited"}
                delay = ready if ready is not None else 10.0 * attempts
                delay = min(delay, MAX_RETRY_WAIT)
                if on_retry:
                    on_retry({"query_attempt": attempts, "code": exc.code,
                              "http_status": exc.http_status, "retry_after": exc.retry_after,
                              "wait_seconds": delay})
                sleep(delay)
                continue
            if exc.status_code in RETRYABLE_STATUS and attempts < MAX_ATTEMPTS:
                delay = 5.0 * attempts
                if on_retry:
                    on_retry({"query_attempt": attempts, "code": exc.code,
                              "http_status": exc.http_status, "retry_after": exc.retry_after,
                              "wait_seconds": delay})
                sleep(delay)
                continue
            return {"metadata": None, "error": exc, "attempts": attempts, "stop": "error"}


def technical_error_for(metadata):
    """Classify transport-level output problems that must not look like answers."""
    if metadata is None:
        return None
    content = metadata.get("content")
    if not isinstance(content, str) or not content.strip():
        return "empty_content"
    if metadata.get("finish_reason") == "length":
        return "truncated"
    return None


def reconcile_checkpoint(destination, log=None):
    """Keep only prediction/audit rows that can be paired in the same order.

    A crash between the two appends leaves one orphan row. Dropping the orphan
    lets the next ``--resume`` retry that query instead of emitting misaligned
    files. Successfully paired rows are never modified.
    """
    predictions = destination / "dev/dev_predictions.jsonl"
    audits = destination / "dev/dev_citation_audit.jsonl"
    if not predictions.exists() or not audits.exists():
        return {"before": 0, "after": 0, "dropped": 0}
    prediction_rows = rows(predictions)
    audit_rows = rows(audits)
    audit_by_id = {}
    for row in audit_rows:
        audit_by_id.setdefault(row["query_id"], row)
    kept_predictions, kept_audits, seen = [], [], set()
    for row in prediction_rows:
        query_id = row["query_id"]
        audit = audit_by_id.get(query_id)
        if audit is None or query_id in seen:
            continue
        seen.add(query_id)
        kept_predictions.append(row)
        kept_audits.append(audit)
    changed = (len(kept_predictions) != len(prediction_rows)
               or len(kept_audits) != len(audit_rows)
               or [row["query_id"] for row in kept_audits] != [row["query_id"] for row in audit_rows])
    summary = {"before": len(prediction_rows), "after": len(kept_predictions),
               "dropped": len(prediction_rows) - len(kept_predictions)}
    if changed:
        rewrite(predictions, kept_predictions)
        rewrite(audits, kept_audits)
    if changed and log is not None:
        log_event(log, {"event": "reconcile", **summary,
                     "audit_before": len(audit_rows), "audit_after": len(kept_audits)})
    return summary


def drop_technical_errors(destination, log=None):
    """Remove flagged rows so a later ``--resume`` retries only those queries."""
    predictions = destination / "dev/dev_predictions.jsonl"
    audits = destination / "dev/dev_citation_audit.jsonl"
    if not predictions.exists() or not audits.exists():
        return []
    prediction_rows = rows(predictions)
    keep = [row for row in prediction_rows if not row.get("technical_error")]
    dropped = [row["query_id"] for row in prediction_rows if row.get("technical_error")]
    if dropped:
        kept_ids = {row["query_id"] for row in keep}
        rewrite(predictions, keep)
        rewrite(audits, [row for row in rows(audits) if row["query_id"] in kept_ids])
        if log is not None:
            log_event(log, {"event": "retry_technical_errors", "dropped": dropped})
    return dropped


def record_policy_note(destination, log=None):
    """Record, once, that the first 50 rows predate the metadata/error policy."""
    manifest = destination / "dev/manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    notes = data.setdefault("notes", [])
    data.setdefault("run_id", destination.name)
    if POLICY_NOTE in notes:
        return False
    notes.append(POLICY_NOTE)
    data.update(rows_without_metadata=50, policy_change_after_row=50,
                updated_at=datetime.now(timezone.utc).isoformat())
    write(manifest, data)
    if log is not None:
        log_event(log, {"event": "policy_note", "note": POLICY_NOTE,
                     "rows_without_metadata": 50, "policy_change_after_row": 50})
    return True


def load_checkpoint(destination):
    predictions = destination / "dev/dev_predictions.jsonl"
    audits = destination / "dev/dev_citation_audit.jsonl"
    if not predictions.exists() or not audits.exists():
        return {}
    records = {}
    for prediction, audit in zip(rows(predictions), rows(audits), strict=True):
        records[prediction["query_id"]] = {
            "query_id": prediction["query_id"],
            "question": prediction["question"],
            "chunk_ids": prediction["chunk_ids"],
            "raw_model_output": prediction["raw_model_output"],
            "result": prediction["result"],
            "audit": audit["claims"],
            "latency_ms": prediction["latency_ms"],
            "attempts": prediction["attempts"],
            "error": prediction.get("error"),
            "response_model": prediction.get("response_model"),
            "response_id": prediction.get("response_id"),
            "finish_reason": prediction.get("finish_reason"),
            "usage": prediction.get("usage"),
            "technical_error": prediction.get("technical_error"),
        }
    return records


def aggregate(records, baseline, model, profile_model):
    baseline_status = Counter(baseline[row["query_id"]]["outcome"] for row in records)
    current_status = Counter(record["result"]["outcome"] for record in records)
    baseline_claims = [claim for row in records for claim in baseline[row["query_id"]]["claims"]]
    current_claims = [claim for record in records for claim in record["audit"]]
    per_query = []
    true_positive = false_positive = false_negative = 0
    for record in records:
        frozen = baseline[record["query_id"]]
        expected = supported_chunks(frozen["claims"])
        actual = supported_chunks(record["audit"])
        precision, recall, f1 = citation_scores(actual, expected)
        true_positive += len(actual & expected)
        false_positive += len(actual - expected)
        false_negative += len(expected - actual)
        per_query.append({
            "query_id": record["query_id"],
            "outcome_qwen": frozen["outcome"],
            "outcome_nemotron": record["result"]["outcome"],
            "same_outcome": frozen["outcome"] == record["result"]["outcome"],
            "claims_qwen": len(frozen["claims"]),
            "claims_nemotron": len(record["audit"]),
            "supported_qwen": len(expected),
            "supported_nemotron": len(actual),
            "supported_rate_qwen": len(expected) / len(frozen["claims"]) if frozen["claims"] else 0.0,
            "supported_rate_nemotron": len(actual) / len(record["audit"]) if record["audit"] else 0.0,
            "citation_precision": precision,
            "citation_recall": recall,
            "citation_f1": f1,
            "latency_ms": record["latency_ms"],
            "attempts": record["attempts"],
            "technical_error": record.get("technical_error"),
        })
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else None
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else None
    micro_f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
    defined_f1 = [row["citation_f1"] for row in per_query if row["citation_f1"] is not None]
    latencies = [record["latency_ms"] for record in records]
    return {
        "model": model,
        "profile_model": profile_model,
        "substitute": model != profile_model,
        "queries": len(records),
        "outcomes": {
            "qwen": {name: baseline_status.get(name, 0) for name in STRATA},
            "nemotron": {name: current_status.get(name, 0) for name in STRATA},
            "agreement": sum(row["same_outcome"] for row in per_query),
        },
        "claims": {
            "qwen": {"total": len(baseline_claims), "status_counts": status_counts(baseline_claims)},
            "nemotron": {"total": len(current_claims), "status_counts": status_counts(current_claims)},
            "supported_rate_qwen": (sum(1 for claim in baseline_claims if claim["status"] == "automated_support")
                                    / len(baseline_claims)) if baseline_claims else 0.0,
            "supported_rate_nemotron": (sum(1 for claim in current_claims if claim["status"] == "automated_support")
                                        / len(current_claims)) if current_claims else 0.0,
        },
        "citations": {
            "true_positive": true_positive, "false_positive": false_positive,
            "false_negative": false_negative,
            "micro_precision": precision, "micro_recall": recall, "micro_f1": micro_f1,
            "macro_f1": statistics.mean(defined_f1) if defined_f1 else None,
            "defined_queries": len(defined_f1),
            "undefined_queries": len(per_query) - len(defined_f1),
        },
        "latency_ms": {
            "p50": percentile(latencies, 0.5), "p95": percentile(latencies, 0.95),
            "mean": statistics.mean(latencies) if latencies else None,
        },
        "retries": sum(row["attempts"] - 1 for row in per_query),
        "per_query": per_query,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=Path("output/diagnostics/docx_full_9f23cb"),
                        help="Frozen run that owns the dev questions and retrieval rankings")
    parser.add_argument("--output", type=Path, required=True, help="New run directory")
    parser.add_argument("--profile", type=Path, help="Profile to evaluate; defaults to the serving profile")
    parser.add_argument("--pause", type=float, default=3.0)
    parser.add_argument("--max-queries", type=int, default=0, help="Stop after N new calls (0 means all)")
    parser.add_argument("--max-requests", type=int, default=DEFAULT_REQUEST_BUDGET,
                        help="Cap generation requests for this batch, including retries")
    parser.add_argument("--resume", action="store_true", help="Skip queries already checkpointed")
    parser.add_argument("--retry-technical-errors", action="store_true",
                        help="On resume, drop rows flagged as technical errors so they run again")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    for name in ("CORPUS_PATH", "INDEX_PATH"):
        value = os.environ.get(name)
        if value and not Path(value).is_absolute():
            os.environ[name] = str((ROOT / value).resolve())

    profile = read_profile(args.profile)
    lock = json.loads((args.output / "lock.json").read_text(encoding="utf-8"))
    if from_lock(lock) != profile:
        raise ValueError("Run lock differs from the selected profile")
    if lock.get("reproducible") is not False or lock.get("run_mode") != "exploratory":
        raise ValueError("Generator dev runs must be marked exploratory and non-reproducible")

    predictions = rows(args.run / "dev/dev_predictions.jsonl")
    baseline = {row["query_id"]: row for row in rows(args.run / "dev/dev_citation_audit.jsonl")}
    retrieval = json.loads((args.run / "retrieval.json").read_text(encoding="utf-8"))
    if [row["query_id"] for row in predictions] != retrieval["ids"][:len(predictions)]:
        raise ValueError("Frozen dev questions differ from the retrieval index")
    rankings = dict(zip(retrieval["ids"], retrieval["rankings"]["bge"]))
    for row in predictions:
        if rankings[row["query_id"]][:profile["top_k"]] != row["chunk_ids"]:
            raise ValueError(f"Frozen retrieval differs for {row['query_id']}")

    source_retrieval = args.output / "retrieval.json"
    if not source_retrieval.exists():
        source_retrieval.write_bytes((args.run / "retrieval.json").read_bytes())

    destination = args.output
    (destination / "dev").mkdir(parents=True, exist_ok=True)
    log = (destination / "dev/run.log").open("a", encoding="utf-8")
    try:
        record_policy_note(destination, log)
        if args.resume:
            reconcile_checkpoint(destination, log)
            if args.retry_technical_errors:
                drop_technical_errors(destination, log)

        client = Generator(profile)
        if client.client is None:
            raise SystemExit("GENERATOR_BASE_URL is not configured")
        base_url = os.environ["GENERATOR_BASE_URL"]
        headers = client.client.headers
        budget = RequestBudget(args.max_requests)

        status = {}
        runtime = load_runtime(profile, status)
        chunks = {chunk["chunk_id"]: chunk for chunk in runtime.chunks}

        existing = load_checkpoint(destination) if args.resume else {}
        pending = [row for row in predictions if row["query_id"] not in existing]
        if args.max_queries:
            pending = pending[:args.max_queries]
        quota_before = quota_snapshot(base_url, headers)
        log_event(log, {"event": "batch_start", "at": datetime.now(timezone.utc).isoformat(),
                     "profile_run_id": profile["run_id"], "model": client.model,
                     "resume": args.resume, "checkpointed": len(existing),
                     "pending": len(pending), "request_budget": args.max_requests,
                     "quota_before": quota_before})
        print(f"profile={profile['run_id']} model={client.model} "
              f"done={len(existing)} pending={len(pending)} "
              f"quota={quota_before.get('remaining')} budget={args.max_requests}", flush=True)

        processed = 0
        stop_reason = None
        last_error = None

        def log_retry(event):
            log_event(log, {"event": "retry", "at": datetime.now(timezone.utc).isoformat(), **event})

        try:
            for index, prediction in enumerate(pending, 1):
                query_id = prediction["query_id"]
                source_chunks = [chunks[chunk_id] for chunk_id in prediction["chunk_ids"]]
                conversation = messages(prediction["question"], source_chunks, profile["prompt"])
                started = time.perf_counter()
                outcome = call_generator(client, conversation, budget, on_retry=log_retry)
                latency = (time.perf_counter() - started) * 1000
                if outcome["stop"]:
                    stop_reason = outcome["stop"]
                    last_error = outcome["error"]
                    log_event(log, {"event": "stop", "at": datetime.now(timezone.utc).isoformat(),
                                 "query_id": query_id, "reason": stop_reason,
                                 "attempts": outcome["attempts"], "requests_used": budget.used,
                                 "error": error_summary(last_error)})
                    print(f"STOP {query_id}: {stop_reason} {error_summary(last_error)}", flush=True)
                    break
                metadata = outcome["metadata"]
                technical_error = technical_error_for(metadata)
                raw = metadata["content"]
                if technical_error == "empty_content":
                    result = {"status": "technical_error", "outcome": "technical_error",
                              "answer": "", "claims": []}
                    audit = []
                else:
                    result, audit = screen(raw, source_chunks, runtime.classify,
                                           profile["semantic_threshold"])
                record = {
                    "query_id": query_id,
                    "question": prediction["question"],
                    "chunk_ids": prediction["chunk_ids"],
                    "raw_model_output": raw,
                    "result": result,
                    "audit": audit,
                    "outcome": result["outcome"],
                    "status": result["status"],
                    "latency_ms": round(latency, 1),
                    "attempts": outcome["attempts"],
                    "error": None,
                    "response_model": metadata.get("response_model"),
                    "response_id": metadata.get("response_id"),
                    "finish_reason": metadata.get("finish_reason"),
                    "usage": metadata.get("usage"),
                    "technical_error": technical_error,
                }
                append(destination / "dev/dev_predictions.jsonl", record)
                append(destination / "dev/dev_citation_audit.jsonl", {
                    "query_id": query_id, "outcome": result["outcome"], "status": result["status"],
                    "claims": audit, "screened_answer": result["answer"],
                })
                existing[query_id] = record
                processed += 1
                log_event(log, {"event": "query", "query_id": query_id,
                             "outcome": result["outcome"], "claims": len(audit),
                             "latency_ms": record["latency_ms"], "attempts": outcome["attempts"],
                             "technical_error": technical_error,
                             "response_model": metadata.get("response_model"),
                             "finish_reason": metadata.get("finish_reason")})
                print(f"[{index}/{len(pending)}] {query_id}: {result['outcome']} "
                      f"({len(audit)} claims, {latency:.0f} ms, attempts={outcome['attempts']}"
                      f"{', technical_error=' + technical_error if technical_error else ''})",
                      flush=True)
                if args.pause and index < len(pending):
                    time.sleep(args.pause)
        except Exception as exc:  # noqa: BLE001 - logged before propagating
            stop_reason = "exception"
            last_error = None
            log_event(log, {"event": "exception", "at": datetime.now(timezone.utc).isoformat(),
                         "type": type(exc).__name__, "message": str(exc)})
            raise
        finally:
            quota_after = quota_snapshot(base_url, headers)
            log_event(log, {"event": "batch_end", "at": datetime.now(timezone.utc).isoformat(),
                         "processed": processed, "checkpointed": len(existing),
                         "expected": len(predictions), "stop_reason": stop_reason,
                         "requests_used": budget.used, "request_budget": budget.limit,
                         "quota_after": quota_after,
                         "error": error_summary(last_error)})

        write(destination / "dev/timing_dev.json", {
            "profile_run_id": profile["run_id"], "model": client.model,
            "processed": processed, "checkpointed": len(existing), "expected": len(predictions),
            "requests_used": budget.used, "request_budget": budget.limit,
            "stop_reason": stop_reason, "quota_before": quota_before, "quota_after": quota_after,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        })

        technical = [row["query_id"] for row in predictions
                     if existing.get(row["query_id"], {}).get("technical_error")]
        if stop_reason or len(existing) != len(predictions):
            write(destination / "dev/progress.json", {
                "status": "incomplete", "checkpointed": len(existing), "expected": len(predictions),
                "stop_reason": stop_reason, "last_error": error_summary(last_error),
                "requests_used": budget.used, "quota_before": quota_before, "quota_after": quota_after,
            })
            print(f"Incomplete: {len(existing)}/{len(predictions)} checkpointed "
                  f"(stop={stop_reason}, requests={budget.used}/{budget.limit})", flush=True)
            raise SystemExit(2)
        if technical:
            write(destination / "dev/progress.json", {
                "status": "technical_error", "checkpointed": len(existing),
                "expected": len(predictions), "technical_errors": technical,
                "stop_reason": stop_reason, "requests_used": budget.used,
                "quota_before": quota_before, "quota_after": quota_after,
            })
            print(f"Technical errors block metrics: {technical}. "
                  "Inspect rows, then rerun with --resume --retry-technical-errors.", flush=True)
            raise SystemExit(3)

        records = [existing[row["query_id"]] for row in predictions]
        metrics = aggregate(records, baseline, client.model, profile["generator"])
        write(destination / "dev/metrics_dev.json",
              dict(run_id=destination.name, technical_errors=[], **metrics))
        print(json.dumps({key: metrics[key] for key in ("outcomes", "claims", "citations",
                                                        "latency_ms", "retries")},
                         ensure_ascii=False, indent=2), flush=True)
        print(destination, flush=True)
    finally:
        log.close()
        if "client" in locals():
            client.close()


if __name__ == "__main__":
    main()
