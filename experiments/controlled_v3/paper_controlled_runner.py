"""Entry point for the controlled LegalRAG paper audit (frozen 300 questions)."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

SUITE = "legalrag-controlled-v3"
STAGES = ("audit", "retrieval", "rerank", "generation")
REQUIRED_ARMS = ["llm_only", "bm25", "minilm", "bge_m3", "rrf", "rrf_rerank"]
DUPLICATE_TEST_IDS = {f"gold_cross_{i:04d}" for i in range(386, 391)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def validate_bundle(inp):
    lock = json.loads((inp / "lock.json").read_text(encoding="utf-8"))
    if lock.get("suite") != SUITE:
        raise ValueError("This is not the controlled v3 bundle; use the new ZIP.")
    for key in ("files_sha256", "code_sha256"):
        for name, expected in lock[key].items():
            p = inp / name
            if not p.is_file() or digest(p) != expected:
                raise ValueError(f"SHA-256 mismatch or missing file: {name}")
    return lock


def test_set(inp):
    rows = read_jsonl(inp / "gold_qa.jsonl")
    qs = [q for q in rows if q.get("split") == "test"]
    if len(qs) != 300 or len({q["id"] for q in qs}) != 300:
        raise ValueError("Frozen test must contain exactly 300 distinct IDs")
    if not DUPLICATE_TEST_IDS <= {q["id"] for q in qs}:
        raise ValueError("Frozen test identity has changed")
    return rows, qs


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def environment():
    info = {"python": sys.version, "platform": platform.platform(), "packages": {}}
    for p in ("torch", "numpy", "sentence-transformers", "transformers",
              "bitsandbytes", "accelerate", "sentencepiece", "underthesea", "scipy"):
        try:
            info["packages"][p] = importlib.metadata.version(p)
        except importlib.metadata.PackageNotFoundError:
            info["packages"][p] = None
    try:
        import torch
        info["cuda_available"] = torch.cuda.is_available()
        if info["cuda_available"]:
            info["gpu"] = torch.cuda.get_device_name(0)
            info["cuda_version"] = torch.version.cuda
    except ImportError:
        info["cuda_available"] = False
    return info


def prepare_run(inp, out, smoke, lock):
    identity = {"suite": SUITE, "lock_sha256": digest(inp / "lock.json"),
                "smoke": smoke, "seed": lock["seed"]}
    path = out / "run_manifest.json"
    if path.exists():
        man = json.loads(path.read_text(encoding="utf-8"))
        if man["identity"] != identity:
            raise ValueError("Output already belongs to a different run. Select a NEW --out; never overwrite old results.")
    else:
        if out.exists() and any(out.iterdir()):
            raise ValueError("Nonempty output directory lacks a compatible manifest. Choose a NEW --out.")
        man = {"identity": identity, "created_at": timestamp(), "stages": {}}
    save(path, man)
    return man


def run_audit(inp, out, smoke=False):
    from paper_v2_metrics import make_variants, audit_variants
    rows, qs = test_set(inp)
    corpus = read_jsonl(inp / "corpus_v1.jsonl")
    corpus = [c for c in corpus if c.get("retrieval_eligible", True)]
    variants = make_variants(qs, corpus)
    names = {"no_hint", "article_only", "instrument_only", "both"}
    if set(variants) != names:
        raise ValueError(f"Unexpected factorial conditions: {set(variants)}")
    for name, values in variants.items():
        if [q["id"] for q in values] != [q["id"] for q in qs]:
            raise ValueError(f"Query IDs/order changed in {name}")
        if any(a["relevant"] != b["relevant"] for a, b in zip(qs, values)):
            raise ValueError(f"Gold references changed in {name}")
        save(out / "audit" / f"{name}.json", values)
    def normalized(s):
        return unicodedata.normalize("NFC", s).strip().casefold()
    historic_dev = {normalized(q["question"]): q["id"] for q in rows if q.get("split") == "dev"}
    overlaps = [{"test_id": q["id"], "historical_dev_id": historic_dev[normalized(q["question"])]}
                for q in qs if normalized(q["question"]) in historic_dev]
    audit = {"n_frozen_test": len(qs), "n_test_with_explicit_article":
             sum(bool(re.search(r"(?i)\bĐiều\s+\d+", q["question"])) for q in qs),
             "historical_exact_text_overlaps": overlaps,
             "n_sensitivity_subset": len(qs) - len(DUPLICATE_TEST_IDS),
             "sensitivity_exclude_ids": sorted(DUPLICATE_TEST_IDS),
             "statement": "Historical regression audit; not an independent holdout. Four paraphrased/structured hint conditions are not new independent questions.",
             "variants": {k: len(v) for k, v in variants.items()},
             "hint_audit": audit_variants(variants),
             "smoke": smoke}
    save(out / "audit" / "split_audit.json", audit)
    print(json.dumps(audit, ensure_ascii=False), flush=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stage", choices=("all", *STAGES), default="all")
    p.add_argument("--smoke", action="store_true", help="Three questions only. Set a separate new output directory.")
    p.add_argument("--arms", nargs="+", choices=REQUIRED_ARMS, help="Only selected generation arms; full generation marks complete.")
    args = p.parse_args(argv)
    if args.arms is not None and args.stage != "generation":
        p.error("--arms requires --stage generation")
    inp, out = args.inputs.resolve(), args.out.resolve()
    if out == inp or inp in out.parents or out in inp.parents:
        p.error("Inputs and results must be separate directories")
    lock = validate_bundle(inp)
    test_set(inp)
    man = prepare_run(inp, out, args.smoke, lock)
    mpath = out / "run_manifest.json"
    env = environment()
    if args.stage != "audit":
        if not env["cuda_available"]:
            raise RuntimeError("CUDA GPU required; enable a Colab GPU runtime.")
        import numpy as np
        import torch
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        torch.manual_seed(lock["seed"])
        np.random.seed(lock["seed"])
    requested = STAGES if args.stage == "all" else (args.stage,)
    for stage in requested:
        requirements = {"rerank": ("retrieval",), "generation": ("retrieval", "rerank")}
        for required in requirements.get(stage, ()):
            if man["stages"].get(required, {}).get("status") != "complete":
                raise RuntimeError(f"Run {required} successfully first in this same output directory.")
        if man["stages"].get(stage, {}).get("status") == "complete":
            print(f"{stage}: already complete for this exact bundle; skipping.", flush=True)
            continue
        man["stages"][stage] = {"status": "running", "start": timestamp(), "environment": env}
        save(mpath, man)
        try:
            if stage == "audit":
                run_audit(inp, out, args.smoke)
            elif stage == "retrieval":
                from paper_v2_retrieval import run_retrieval
                run_retrieval(inp, out, smoke=args.smoke)
            elif stage == "rerank":
                from paper_v2_retrieval import run_rerank
                run_rerank(inp, out, smoke=args.smoke)
            elif stage == "generation":
                from paper_v2_generation import run_generation
                run_generation(inp, out, arms=args.arms, max_questions=3 if args.smoke else None)
            partial = stage == "generation" and args.arms is not None and set(args.arms) != set(REQUIRED_ARMS)
            man["stages"][stage]["status"] = "partial" if partial else "complete"
            man["stages"][stage]["finish"] = timestamp()
            save(mpath, man)
        except BaseException as exc:
            man["stages"][stage]["status"] = "failed"
            man["stages"][stage]["error"] = f"{type(exc).__name__}: {exc}"
            save(mpath, man)
            raise
    print("REQUESTED_STAGES_FINISHED", flush=True)


if __name__ == "__main__":
    main()
