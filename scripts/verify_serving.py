"""Compare a running API and the offline evidence audit to the frozen dev run."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

import httpx

from legal_rag.serving.grounding import screen
from legal_rag.serving.profile import from_lock, read_profile
from legal_rag.serving.runtime import load_runtime


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def compare(run, stage, destination, base_url, code_revision=None, profile_path=None):
    profile = read_profile(profile_path)
    lock = read(run / "lock.json")
    if profile != from_lock(lock):
        raise ValueError("Research lock differs from serving profile")
    predictions = rows(run / "dev/dev_predictions.jsonl")
    audit = rows(run / "dev/dev_citation_audit.jsonl")
    reference = read(run / "retrieval.json")
    ids = [p["query_id"] for p in predictions]
    if not ids or ids != reference["ids"][:len(ids)] or ids != [a["query_id"] for a in audit]:
        raise ValueError("Frozen dev rows are missing or misaligned")
    for pred, rank in zip(predictions, reference["rankings"]["bge"]):
        if pred["chunk_ids"] != rank[:profile["top_k"]]:
            raise ValueError("Frozen generation inputs differ from frozen dev rankings")
    config = {"profile": profile, "stage": stage, "run_id": destination.name,
              "git_commit": code_revision or subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "packages": {k:version(k) for k in ("torch", "transformers", "sentence-transformers", "numpy", "fastapi")},
              "reference_lock_sha256": hashlib.sha256((run / "lock.json").read_bytes()).hexdigest()}
    write(destination / "config.json", config)
    metrics = {"checked": 0, "differences": 0, "status": "running"}
    try:
        with (destination / "run.log").open("x", encoding="utf-8") as log, httpx.Client(
            base_url=base_url, timeout=150, trust_env=False
        ) as client:
            if stage == "replay":
                runtime = load_runtime(profile, {})
                by_id = {c["chunk_id"]: c for c in runtime.chunks}
            else:
                ready = client.get("/health/ready")
                config["readiness"] = ready.json()
                write(destination / "config.json", config)
                ready.raise_for_status()
                if ready.json()["run_id"] != profile["run_id"]:
                    raise ValueError("API is serving another profile")
            for pred, expected in zip(predictions, audit, strict=True):
                query_id = pred["query_id"]
                if stage == "retrieve":
                    response = client.post("/v1/retrieve", json={"question": pred["question"]})
                    response.raise_for_status()
                    actual = [h["chunk_id"] for h in response.json()["hits"]]
                    target = pred["chunk_ids"]
                elif stage == "replay":
                    chunks = [by_id[i] for i in pred["chunk_ids"]]
                    raw = pred["raw_model_output"]
                    result, checked = screen(raw, chunks, runtime.classify, profile["semantic_threshold"])
                    def details(claims):
                        return [[c.get("source"), c.get("chunk_id"), c.get("quote"), c["status"]] for c in claims]
                    actual = [result["outcome"], details(checked), result["answer"]]
                    target = [expected["outcome"], details(expected["claims"]), expected["screened_answer"]]
                else:
                    response = client.post("/v1/answer", json={"question": pred["question"]})
                    response.raise_for_status()
                    answer = response.json()
                    if answer["status"] not in {"answered", "insufficient_evidence"}:
                        raise ValueError(f"Unexpected live outcome: {answer['status']}")
                    actual, target = answer["retrieved_chunk_ids"], pred["chunk_ids"]
                    print(json.dumps(answer, ensure_ascii=False), file=log)
                metrics["checked"] += 1
                equal = actual == target
                metrics["differences"] += int(not equal)
                record = {"query_id": query_id, "match": equal}
                if not equal:
                    record.update(actual=actual, expected=target)
                print(json.dumps(record, ensure_ascii=False), file=log, flush=True)
                if stage == "live":
                    break
        metrics["status"] = "different" if metrics["differences"] else "passed"
    except Exception as error:
        metrics.update(status="incomplete", error=str(error))
        raise
    finally:
        write(destination / "metrics.json", metrics)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["retrieve", "replay", "live"])
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--output", type=Path, default=Path("output/diagnostics"))
    parser.add_argument("--profile", type=Path, help="Profile to verify; defaults to the serving profile")
    parser.add_argument("--code-revision", help="Source commit of the image when running outside a checkout")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = args.output / f"serving_{args.stage}_{stamp}_{uuid4().hex[:8]}"
    dest.mkdir(parents=True, exist_ok=False)
    print(dest, flush=True)
    sys.exit(compare(args.run, args.stage, dest, args.url, args.code_revision, args.profile)["status"] != "passed")
