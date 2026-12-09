"""Compare the configured substitute generator with the frozen Qwen dev outputs.

The experiment keeps the frozen corpus, index, retriever, top-5, prompt and
grounding rules. Only the generator endpoint changes. It never touches the
dev/test sets and never reads gold answers into the prompt.
"""

import argparse
import json
import math
import os
import random
import statistics
import subprocess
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
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def allocate(counts, total):
    """Largest-remainder allocation with a deterministic strata tie-break."""
    population = sum(counts.values())
    allocation = {name: total * counts[name] // population for name in STRATA}
    remainders = {name: total * counts[name] % population for name in STRATA}
    order = sorted(STRATA, key=lambda name: (-remainders[name], STRATA.index(name)))
    for name in order[:total - sum(allocation.values())]:
        allocation[name] += 1
    for name in STRATA:
        if allocation[name] > counts[name]:
            raise ValueError(f"Not enough {name} rows for the requested sample")
    return allocation


def select(predictions, count, seed):
    by_outcome = {name: [row for row in predictions if row["outcome"] == name] for name in STRATA}
    allocation = allocate({name: len(by_outcome[name]) for name in STRATA}, count)
    generator = random.Random(seed)
    selected = []
    for name in STRATA:
        selected.extend(generator.sample(by_outcome[name], allocation[name]))
    order = {row["query_id"]: index for index, row in enumerate(predictions)}
    return sorted(selected, key=lambda row: order[row["query_id"]]), allocation


def percentile(values, fraction):
    if not values:
        return None
    data = sorted(values)
    return data[max(0, math.ceil(fraction * len(data)) - 1)]


def citation_scores(actual, expected):
    """Return (precision, recall, F1) of the accepted-citation sets.

    When neither generator emits an accepted citation the overlap is undefined,
    so the triplet is ``None``. Reporting 1.0 there would overstate agreement.
    """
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


def git_commit():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def aggregate(selected, records, audits_by_id, model, profile_model, sample_count):
    """Build the metrics document from the sample and the two per-query sources."""
    qwen_status = Counter(audits_by_id[row["query_id"]]["outcome"] for row in selected)
    nemotron_status = Counter(record["result"]["outcome"] for record in records)
    qwen_claims = [claim for row in selected for claim in audits_by_id[row["query_id"]]["claims"]]
    nemotron_claims = [claim for record in records for claim in record["audit"]]
    per_query = []
    true_positive = false_positive = false_negative = 0
    for prediction, record in zip(selected, records, strict=True):
        frozen = audits_by_id[prediction["query_id"]]
        qwen_supported = supported_chunks(frozen["claims"])
        nemotron_supported = supported_chunks(record["audit"])
        precision, recall, f1 = citation_scores(nemotron_supported, qwen_supported)
        true_positive += len(nemotron_supported & qwen_supported)
        false_positive += len(nemotron_supported - qwen_supported)
        false_negative += len(qwen_supported - nemotron_supported)
        per_query.append({
            "query_id": prediction["query_id"],
            "outcome_qwen": frozen["outcome"],
            "outcome_nemotron": record["result"]["outcome"],
            "same_outcome": frozen["outcome"] == record["result"]["outcome"],
            "claims_qwen": len(frozen["claims"]),
            "claims_nemotron": len(record["audit"]),
            "supported_qwen": len(qwen_supported),
            "supported_nemotron": len(nemotron_supported),
            "supported_rate_qwen": len(qwen_supported) / len(frozen["claims"]) if frozen["claims"] else 0.0,
            "supported_rate_nemotron": len(nemotron_supported) / len(record["audit"]) if record["audit"] else 0.0,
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
        "sample_count": sample_count,
        "outcomes": {
            "qwen": {name: qwen_status.get(name, 0) for name in STRATA},
            "nemotron": {name: nemotron_status.get(name, 0) for name in STRATA},
            "agreement": sum(row["same_outcome"] for row in per_query),
        },
        "claims": {
            "qwen": {"total": len(qwen_claims), "status_counts": status_counts(qwen_claims)},
            "nemotron": {"total": len(nemotron_claims), "status_counts": status_counts(nemotron_claims)},
            "supported_rate_qwen": (sum(1 for claim in qwen_claims if claim["status"] == "automated_support")
                                    / len(qwen_claims)) if qwen_claims else 0.0,
            "supported_rate_nemotron": (sum(1 for claim in nemotron_claims
                                            if claim["status"] == "automated_support")
                                        / len(nemotron_claims)) if nemotron_claims else 0.0,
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
    parser.add_argument("--run", type=Path, default=Path("output/diagnostics/docx_full_9f23cb"))
    parser.add_argument("--profile", type=Path, help="Profile to test; defaults to the serving profile")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pause", type=float, default=3.0)
    parser.add_argument("--recompute", action="store_true",
                        help="Rebuild metrics and report from an existing per_query.jsonl")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    for name in ("CORPUS_PATH", "INDEX_PATH"):
        value = os.environ.get(name)
        if value and not Path(value).is_absolute():
            os.environ[name] = str((ROOT / value).resolve())

    profile = read_profile(args.profile)
    lock_path = args.run / "lock.json"
    if lock_path.exists():
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        if from_lock(lock) != profile:
            raise ValueError("Research lock differs from serving profile")

    predictions = rows(args.run / "dev/dev_predictions.jsonl")
    audits = rows(args.run / "dev/dev_citation_audit.jsonl")
    retrieval = json.loads((args.run / "retrieval.json").read_text(encoding="utf-8"))
    if len(predictions) != len(audits) or [row["query_id"] for row in predictions] != [row["query_id"] for row in audits]:
        raise ValueError("Frozen dev rows are missing or misaligned")
    reference = {query_id: ranking for query_id, ranking in zip(retrieval["ids"], retrieval["rankings"]["bge"])}
    for prediction in predictions:
        if reference[prediction["query_id"]][:profile["top_k"]] != prediction["chunk_ids"]:
            raise ValueError(f"Frozen retrieval differs for {prediction['query_id']}")

    selected, allocation = select(predictions, args.count, args.seed)
    if len({row["query_id"] for row in selected}) != args.count:
        raise ValueError("Sample contains duplicate query IDs")
    audits_by_id = {row["query_id"]: row for row in audits}
    destination = args.output

    if args.recompute:
        if not (destination / "per_query.jsonl").exists():
            raise SystemExit(f"No per_query.jsonl under {destination}")
        records = rows(destination / "per_query.jsonl")
        if [record["query_id"] for record in records] != [row["query_id"] for row in selected]:
            raise ValueError("Existing per_query.jsonl does not match the sample")
        config = json.loads((destination / "config.json").read_text(encoding="utf-8"))
        metrics = aggregate(selected, records, audits_by_id, config["generator"]["model"],
                            profile["generator"], args.count)
        write(destination / "metrics.json", dict(run_id=destination.name, **metrics))
        (destination / "report.md").write_text(
            render_report(config, dict(run_id=destination.name, **metrics)), encoding="utf-8")
        print(destination, flush=True)
        return

    client = Generator(profile)
    if client.client is None:
        raise SystemExit("GENERATOR_BASE_URL is not configured")
    quota = preflight(os.environ["GENERATOR_BASE_URL"], client.client.headers)
    if quota.get("remaining") is not None and quota["remaining"] < args.count + 3:
        raise SystemExit(f"Free daily quota is too low: {quota['remaining']} remaining, "
                         f"need {args.count + 3}")

    status = {}
    runtime = load_runtime(profile, status)
    chunks = {chunk["chunk_id"]: chunk for chunk in runtime.chunks}

    destination.mkdir(parents=True, exist_ok=False)
    write(destination / "sample.json", {
        "query_ids": [row["query_id"] for row in selected],
        "count": args.count, "seed": args.seed, "allocation": allocation,
        "strata": {name: len([row for row in predictions if row["outcome"] == name]) for name in STRATA},
    })

    config = {
        "run_id": destination.name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "git_commit": git_commit(),
        "source_run": str(args.run),
        "profile": {name: profile[name] for name in (
            "run_id", "corpus_sha256", "index_sha256", "prompt_sha256", "generator",
            "generator_revision", "verifier", "nli_revision", "top_k", "max_new_tokens",
            "semantic_threshold", "seed")},
        "generator": {
            "model": client.model, "profile_model": profile["generator"],
            "substitute": client.model != profile["generator"],
            "disable_reasoning": client.disable_reasoning,
            "info": client.info(),
        },
        "sample": {"count": args.count, "seed": args.seed, "allocation": allocation},
        "packages": {name: version(name) for name in (
            "torch", "transformers", "sentence-transformers", "numpy", "fastapi")},
        "components": status,
        "quota": dict(quota, needed=args.count),
    }
    write(destination / "config.json", config)

    records = []
    log = (destination / "run.log").open("x", encoding="utf-8")
    try:
        for index, prediction in enumerate(selected, 1):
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
                raise RuntimeError(f"Generator failed for {query_id}: {error}")
            result, audit = screen(raw, source_chunks, runtime.classify, profile["semantic_threshold"])
            record = {
                "query_id": query_id,
                "chunk_ids": prediction["chunk_ids"],
                "raw": raw,
                "result": result,
                "audit": audit,
                "latency_ms": round(latency, 1),
                "attempts": attempts,
                "error": error,
            }
            records.append(record)
            with (destination / "per_query.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(json.dumps({"query_id": query_id, "outcome": result["outcome"],
                              "claims": len(audit), "latency_ms": record["latency_ms"]}),
                  file=log, flush=True)
            print(f"[{index}/{args.count}] {query_id}: {result['outcome']} "
                  f"({len(audit)} claims, {latency:.0f} ms)", flush=True)
            if args.pause and index < args.count:
                time.sleep(args.pause)
    finally:
        log.close()

    headers = dict(client.client.headers)
    config["quota"]["after"] = preflight(os.environ["GENERATOR_BASE_URL"], headers)
    write(destination / "config.json", config)
    client.close()

    metrics = aggregate(selected, records, audits_by_id, client.model, profile["generator"], args.count)
    write(destination / "metrics.json", dict(run_id=destination.name, **metrics))
    (destination / "report.md").write_text(
        render_report(config, dict(run_id=destination.name, **metrics)), encoding="utf-8")
    print(destination, flush=True)


def render_report(config, metrics):
    qwen = metrics["outcomes"]["qwen"]
    nemotron = metrics["outcomes"]["nemotron"]
    claims_qwen = metrics["claims"]["qwen"]
    claims_nemotron = metrics["claims"]["nemotron"]
    citations = metrics["citations"]
    lines = [
        f"# So sánh generator thay thế trên dev (n={metrics['sample_count']})",
        "",
        f"- Model: `{metrics['model']}` (thay thế: {metrics['substitute']})",
        f"- Generator gốc trong profile: `{metrics['profile_model']}`",
        f"- Git commit: `{config['git_commit']}`",
        f"- Mẫu: {config['sample']['count']} câu, seed {config['sample']['seed']}, "
        f"phân tầng {config['sample']['allocation']}",
        "- Đây là kiểm tra khả năng thay thế vận hành, không phải so sánh khoa học hai model.",
        "",
        "## Biểu đồ",
        "",
        "![Outcome](figures/outcomes.png)",
        "",
        "![Trạng thái claim](figures/claim_status.png)",
        "",
        "![Tỉ lệ claim được chấp nhận](figures/supported_rate_paired.png)",
        "",
        "![Trùng trích dẫn](figures/citation_f1.png)",
        "",
        "![Độ trễ](figures/latency.png)",
        "",
        "## Outcome",
        "",
        "| Outcome | Qwen | Nemotron |",
        "|---|---:|---:|",
    ]
    for name in STRATA:
        lines.append(f"| {name} | {qwen.get(name, 0)} | {nemotron.get(name, 0)} |")
    lines += ["", f"Số câu cùng outcome: **{metrics['outcomes']['agreement']}/{metrics['sample_count']}**."]
    lines += ["", "## Claim status", "", "| Status | Qwen | Nemotron |", "|---|---:|---:|"]
    for name in CLAIM_STATUSES:
        lines.append(f"| {name} | {claims_qwen['status_counts'].get(name, 0)} | "
                     f"{claims_nemotron['status_counts'].get(name, 0)} |")
    lines += [
        "", f"- Tổng claim: Qwen {claims_qwen['total']}, Nemotron {claims_nemotron['total']}.",
        f"- Tỉ lệ được chấp nhận: Qwen {metrics['claims']['supported_rate_qwen']:.1%}, "
        f"Nemotron {metrics['claims']['supported_rate_nemotron']:.1%}.",
        "", "## Trích dẫn so với Qwen",
        "",
        f"- Micro precision: {citations['micro_precision']}",
        f"- Micro recall: {citations['micro_recall']}",
        f"- Micro F1: {citations['micro_f1']}",
        f"- Macro F1: {citations['macro_f1']} "
        f"({citations['defined_queries']} câu xác định, {citations['undefined_queries']} câu bỏ trống hai phía)",
        "", "## Độ trễ (Nemotron)",
        "",
        f"- p50: {metrics['latency_ms']['p50']} ms",
        f"- p95: {metrics['latency_ms']['p95']} ms",
        f"- mean: {metrics['latency_ms']['mean']:.0f} ms",
        "", "## Từng câu", "",
        "| Query | Qwen | Nemotron | Claim Qwen | Claim Nemotron | Citation F1 | Latency (ms) |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for row in metrics["per_query"]:
        f1 = "n/a" if row["citation_f1"] is None else f"{row['citation_f1']:.2f}"
        lines.append(f"| {row['query_id']} | {row['outcome_qwen']} | {row['outcome_nemotron']} | "
                     f"{row['claims_qwen']} | {row['claims_nemotron']} | {f1} | "
                     f"{row['latency_ms']:.0f} |")
    lines += [
        "", "## Hạn chế",
        "",
        "- Mẫu nhỏ, chọn phân tầng theo outcome Qwen; chỉ mô tả, không suy rộng cho toàn dev.",
        "- Vì phân tầng theo outcome Qwen, tỉ lệ cùng outcome không phải ước lượng không chệch cho toàn dev.",
        "- Model thay thế khác kiến trúc, quantization và phần cứng; không kết luận model nào tốt hơn.",
        "- Endpoint free có revision/quantization `TBD`, có thể đổi weights hoặc giới hạn tốc độ.",
        "- Citation F1 so sánh tập chunk được grounding chấp nhận; `n/a` khi cả hai phía không có trích dẫn nào.",
        "- `supported_rate` là proxy theo grounding tự động, không thay thế đánh giá của người.",
        f"- Lần chạy dùng working tree tại commit `{config['git_commit']}` cộng script so sánh trong PR này; "
        "logic sinh và kiểm chứng lấy từ module serving đóng băng.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
