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
from fastapi import HTTPException

from legal_rag.serving.api import Generator
from legal_rag.serving.grounding import messages, screen
from legal_rag.serving.profile import from_lock, read_profile
from legal_rag.serving.runtime import load_runtime

ROOT = Path(__file__).resolve().parents[1]
STRATA = ("answered", "abstained", "invalid_json")
CLAIM_STATUSES = ("automated_support", "quote_unverified", "wrong_document", "needs_review",
                  "automated_contradiction", "source_outside_context", "invalid_claim")


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def append(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False) + "\n")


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
        }
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=Path("output/diagnostics/docx_full_9f23cb"),
                        help="Frozen run that owns the dev questions and retrieval rankings")
    parser.add_argument("--output", type=Path, required=True, help="New run directory")
    parser.add_argument("--profile", type=Path, help="Profile to evaluate; defaults to the serving profile")
    parser.add_argument("--pause", type=float, default=3.0)
    parser.add_argument("--max-queries", type=int, default=0, help="Stop after N new calls (0 means all)")
    parser.add_argument("--resume", action="store_true", help="Skip queries already checkpointed")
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

    client = Generator(profile)
    if client.client is None:
        raise SystemExit("GENERATOR_BASE_URL is not configured")
    quota = preflight(os.environ["GENERATOR_BASE_URL"], client.client.headers)

    status = {}
    runtime = load_runtime(profile, status)
    chunks = {chunk["chunk_id"]: chunk for chunk in runtime.chunks}

    destination = args.output
    existing = load_checkpoint(destination) if args.resume else {}
    pending = [row for row in predictions if row["query_id"] not in existing]
    if args.max_queries:
        pending = pending[:args.max_queries]
    print(f"profile={profile['run_id']} model={client.model} "
          f"done={len(existing)} pending={len(pending)} quota={quota.get('remaining')}", flush=True)

    (destination / "dev").mkdir(parents=True, exist_ok=True)
    log = (destination / "dev/run.log").open("a", encoding="utf-8")
    processed = 0
    try:
        for index, prediction in enumerate(pending, 1):
            query_id = prediction["query_id"]
            source_chunks = [chunks[chunk_id] for chunk_id in prediction["chunk_ids"]]
            conversation = messages(prediction["question"], source_chunks, profile["prompt"])
            started = time.perf_counter()
            attempts = 0
            error = None
            raw = None
            while attempts < 3:
                attempts += 1
                try:
                    raw = client.generate(conversation)
                    break
                except HTTPException as exc:
                    error = exc.detail
                    if exc.status_code not in {502, 503, 504} or exc.detail == "generator_unconfigured":
                        raise
                    if attempts < 3:
                        time.sleep(5 * attempts)
            latency = (time.perf_counter() - started) * 1000
            if raw is None:
                print(f"STOP {query_id}: {error}", flush=True)
                break
            result, audit = screen(raw, source_chunks, runtime.classify, profile["semantic_threshold"])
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
                "attempts": attempts,
                "error": error,
            }
            append(destination / "dev/dev_predictions.jsonl", record)
            append(destination / "dev/dev_citation_audit.jsonl", {
                "query_id": query_id, "outcome": result["outcome"], "status": result["status"],
                "claims": audit, "screened_answer": result["answer"],
            })
            existing[query_id] = record
            processed += 1
            print(json.dumps({"query_id": query_id, "outcome": result["outcome"],
                              "claims": len(audit), "latency_ms": record["latency_ms"]}),
                  file=log, flush=True)
            print(f"[{index}/{len(pending)}] {query_id}: {result['outcome']} "
                  f"({len(audit)} claims, {latency:.0f} ms)", flush=True)
            if args.pause and index < len(pending):
                time.sleep(args.pause)
    finally:
        log.close()
        client.close()

    write(destination / "dev/timing_dev.json", {
        "profile_run_id": profile["run_id"], "model": client.model,
        "processed": processed, "checkpointed": len(existing), "expected": len(predictions),
        "quota_before": quota, "generated_at": datetime.now(timezone.utc).isoformat(),
    })
    if len(existing) != len(predictions):
        write(destination / "dev/progress.json", {
            "status": "incomplete", "checkpointed": len(existing), "expected": len(predictions),
            "last_error": error,
        })
        print(f"Incomplete: {len(existing)}/{len(predictions)} checkpointed", flush=True)
        raise SystemExit(2)

    records = [existing[row["query_id"]] for row in predictions]
    metrics = aggregate(records, baseline, client.model, profile["generator"])
    write(destination / "dev/metrics_dev.json", dict(run_id=destination.name, **metrics))
    print(json.dumps({key: metrics[key] for key in ("outcomes", "claims", "citations",
                                                    "latency_ms", "retries")},
                     ensure_ascii=False, indent=2), flush=True)
    print(destination, flush=True)


if __name__ == "__main__":
    main()
