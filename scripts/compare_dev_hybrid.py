"""Compare a frozen BGE-M3 dev run with BM25 + BGE-M3 using RRF."""

import argparse
import gzip
import json
import pickle
import subprocess
import zipfile
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from legal_rag.evaluation.retrieval import evaluate_retrieval, is_relevant
from legal_rag.qa.schema import load_qa
from legal_rag.retrieval.bm25 import BM25Index, TOKENIZER
from legal_rag.retrieval.chunks import fingerprint
from legal_rag.retrieval.hybrid import rrf_fusion

from study_clause_intro import PROMPT_FIELDS, nfc, passage, read_jsonl, sha, write_json


class RankedDev:
    """Expose precomputed rankings to the standard retrieval evaluator."""

    def __init__(self, rankings):
        self.rankings = rankings

    def search(self, query, k):
        return self.rankings[query][:k]


def prepare(args):
    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer

    baseline = args.baseline
    context = gzip.decompress((baseline / f"{baseline.name}_dev_inputs.json.gz").read_bytes())
    baseline_input = json.loads(context)
    baseline_rank = baseline_input["rows"]["dev"]
    base_config = json.loads((baseline / "dev_base/config_dev_base.json").read_text(encoding="utf-8"))
    settings = baseline_input["retrieval"]["dev"]
    freeze = json.loads((baseline / "frozen_config.json").read_text(encoding="utf-8"))
    spec = json.loads(args.repair.read_text(encoding="utf-8"))
    if (sha(context) != base_config["input_sha256"] or base_config["context_policy"] != "point_only"
            or base_config["top_k"] != args.top_k or sha(args.repair.read_bytes()) != settings["repair_sha256"]
            or sha(args.qa.read_bytes()) != settings["qa_sha256"]
            or sha(args.original_test.read_bytes()) != freeze["original_test_sha256"]
            or sha(args.index.read_bytes()) != settings["index_sha256"]
            or args.model.name != settings["revision"]):
        raise ValueError("A frozen baseline input or configuration has changed")

    records = load_qa(args.qa, split="dev")
    if [(q.id, q.question) for q in records] != [(r["query_id"], r["question"]) for r in baseline_rank]:
        raise ValueError("The compared queries differ from the frozen dev run")
    if len({q.question for q in records}) != len(records) or any(q.mentions_article_number for q in records):
        raise ValueError("Expected unique questions without article numbers")
    chunks = [c for c in read_jsonl(args.corpus) if c.get("retrieval_eligible", True)]
    if fingerprint(chunks) != settings["eligible_fingerprint"] or len(chunks) != settings["candidate_chunks"]:
        raise ValueError("The eligible corpus differs from the generation baseline")
    chunk_ids = [c["chunk_id"] for c in chunks]
    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Duplicate corpus chunk IDs")

    with args.index.open("rb") as stream:
        index = pickle.load(stream)
    if index["model_revision"] != settings["revision"] or index["max_length"] != settings["max_length"]:
        raise ValueError("Embedding model or token limit differs")
    vectors = dict(zip(index["doc_ids"], index["embeddings"], strict=True))
    repaired = {r["set"].get("chunk_id", r["chunk_id"]) for r in spec["updates"]}
    repaired.add(spec["addition"]["set"]["chunk_id"])
    patch_chunks = [c for c in chunks if c["chunk_id"] in repaired]
    if len(patch_chunks) != len(repaired):
        raise ValueError("A repaired chunk is missing")

    torch.set_num_threads(args.threads)
    model = SentenceTransformer(str(args.model), device="cpu", local_files_only=True)
    model.max_seq_length = settings["max_length"]
    patch_vectors = model.encode(
        [passage(c) for c in patch_chunks], batch_size=16, normalize_embeddings=True, convert_to_numpy=True,
    )
    vectors.update(zip([c["chunk_id"] for c in patch_chunks], patch_vectors, strict=True))
    queries = model.encode(
        [nfc(q.question) for q in records], batch_size=16, normalize_embeddings=True, convert_to_numpy=True,
    )
    score_matrix = queries @ np.stack([vectors[key] for key in chunk_ids]).T
    top_indices = np.argsort(-score_matrix, axis=1, kind="stable")[:, :args.fetch_k]
    dense = {}
    for record, scores, indices, original in zip(records, score_matrix, top_indices, baseline_rank, strict=True):
        ranking = [(chunk_ids[i], float(scores[i]), chunks[i]) for i in indices]
        if [key for key, _, _ in ranking[:args.top_k]] != original["chunk_ids"]:
            raise ValueError(f"Cannot reuse prior dense generation. Ranking changed for {record.id}")
        for key, _, chunk in ranking[:args.top_k]:
            if {f: chunk.get(f) for f in PROMPT_FIELDS} != baseline_input["chunks"][key]:
                raise ValueError(f"Cannot reuse prior dense generation. Source text changed: {key}")
        dense[record.question] = ranking
    print(f"Verified {len(records)} unchanged dense prompt inputs.", flush=True)

    if TOKENIZER != "underthesea":
        raise ValueError("Use the previous BM25 Vietnamese tokenizer")
    bm25 = BM25Index(k1=args.bm25_k1, b=args.bm25_b)
    bm25.add_documents([dict(c, content=nfc(c["content"])) for c in chunks])
    bm25_ranks = {q.question: bm25.search(nfc(q.question), k=args.fetch_k) for q in records}
    hybrid = {q.question: rrf_fusion(bm25_ranks[q.question], dense[q.question], k=args.rrf_k, top_k=args.top_k)
              for q in records}
    if any(len(r) != args.top_k for r in hybrid.values()):
        raise ValueError("A hybrid query returned fewer than top_k chunks")
    arms = {"dense": dense, "hybrid_rrf": hybrid}
    settings = dict(
        settings, method="hybrid_rrf", fusion="rrf", rrf_k=args.rrf_k, candidates_per_retriever=args.fetch_k,
        bm25={"tokenizer": TOKENIZER, "version": version(TOKENIZER), "k1": args.bm25_k1, "b": args.bm25_b,
              "text": "NFC content only"},
        qa_split="dev", original_test_sha256=freeze["original_test_sha256"], source_dense_run=baseline.name,
        source_dense_input_sha256=sha(context), corpus_file_sha256=sha(args.corpus.read_bytes()),
        comparison_code_sha256=sha(Path(__file__).read_bytes()),
        comparison_git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        retrieval_packages={p: version(p) for p in ("torch", "numpy", "transformers", "sentence-transformers")},
    )
    runs = {
        arm: evaluate_retrieval(records, RankedDev(ranking), k_values=[1, 3, args.top_k], level="article")
        for arm, ranking in arms.items()
    }
    paired = []
    for q in records:
        base = dense[q.question][:args.top_k]
        changed = hybrid[q.question]
        paired.append({
            "query_id": q.id,
            "dense_hit": any(is_relevant(c, q.relevant, "article") for _, _, c in base),
            "hybrid_hit": any(is_relevant(c, q.relevant, "article") for _, _, c in changed),
            "same_order": [key for key, _, _ in base] == [key for key, _, _ in changed],
            "overlap_top5": len({key for key, _, _ in base} & {key for key, _, _ in changed}),
            "dense_candidates": [[key, score] for key, score, _ in dense[q.question]],
            "bm25_candidates": [[key, score] for key, score, _ in bm25_ranks[q.question]],
        })
    prompts = [{"query_id": q.id, "question": q.question,
                "chunk_ids": [key for key, _, _ in hybrid[q.question]]} for q in records]
    selected = {key: {f: c.get(f) for f in PROMPT_FIELDS} for row in hybrid.values() for key, _, c in row}
    payload = {"rows": {"dev": prompts}, "chunks": selected, "retrieval": {"dev": settings}, "clause_parents": {}}
    blob = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / f"{args.out.name}_dev_inputs.json.gz").open("xb") as stream:
        stream.write(gzip.compress(blob, mtime=0))
    write_json(args.out / "retrieval_comparison.json", {
        "run_id": args.out.name, "settings": settings, "generation_input_sha256": sha(blob),
        "results": runs, "paired": paired,
        "paired_hit_at_5": dict(Counter(f"{int(r['dense_hit'])}_{int(r['hybrid_hit'])}" for r in paired)),
    })


def bundle_rows(archive, name):
    return [json.loads(line) for line in archive.read(name).decode("utf-8").splitlines() if line]


def read_generation(archive_path, phase):
    with zipfile.ZipFile(archive_path) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Damaged archive: {archive_path}")
        config = json.loads(archive.read(f"config_{phase}.json"))
        metrics = json.loads(archive.read(f"metrics_{phase}.json"))["splits"][phase]
        audit = bundle_rows(archive, f"{phase}_citation_audit.jsonl")
        predictions = bundle_rows(archive, f"{phase}_predictions.jsonl")
    return config, metrics, audit, predictions


def compare(args):
    out, base = args.out, args.baseline
    report = json.loads((out / "retrieval_comparison.json").read_text(encoding="utf-8"))
    dense_zip = base / f"{base.name}_dev_base.zip"
    hybrid_zip = out / f"{out.name}_dev_hybrid.zip"
    a, b = read_generation(dense_zip, "dev_base"), read_generation(hybrid_zip, "dev_hybrid")
    variables = {"run_id", "retrieval", "input_sha256"}
    if {k: v for k, v in a[0].items() if k not in variables} != {k: v for k, v in b[0].items() if k not in variables}:
        raise ValueError("Generator, verifier, prompt or inference configurations differ")
    if (b[0]["input_sha256"] != report["generation_input_sha256"]
            or a[0]["input_sha256"] != report["settings"]["source_dense_input_sha256"]
            or sha(args.original_test.read_bytes()) != report["settings"]["original_test_sha256"]):
        raise ValueError("An input checksum differs")

    cases = []
    for original, candidate, old_pred, new_pred, retr in zip(a[2], b[2], a[3], b[3], report["paired"], strict=True):
        qid = original["query_id"]
        if (qid != candidate["query_id"] or qid != old_pred["query_id"]
                or qid != new_pred["query_id"] or qid != retr["query_id"]
                or old_pred["question"] != new_pred["question"]
                or (old_pred["chunk_ids"] == new_pred["chunk_ids"]) != retr["same_order"]):
            raise ValueError("Unpaired generation results")
        supported = [any(c["status"] == "automated_support" for c in out["claims"])
                     for out in (original, candidate)]
        cases.append({"query_id": qid, "question": old_pred["question"], "dense_supported": supported[0],
                      "hybrid_supported": supported[1], "same_top5_order": retr["same_order"],
                      "dense_article_hit": retr["dense_hit"], "hybrid_article_hit": retr["hybrid_hit"]})
    for i, key in enumerate(("dense_supported", "hybrid_supported")):
        metrics = (a, b)[i][1]
        if metrics["queries"] != len(cases) or metrics["with_supported_claim"] != sum(row[key] for row in cases):
            raise ValueError("Generation counts do not match the citation audit")
    counts = Counter(f"{int(row['dense_supported'])}_{int(row['hybrid_supported'])}" for row in cases)
    write_json(out / "generation_comparison.json", {
        "run_id": out.name, "dense_archive_sha256": sha(dense_zip.read_bytes()),
        "hybrid_archive_sha256": sha(hybrid_zip.read_bytes()),
        "metrics": {"dense": a[1], "hybrid_rrf": b[1]}, "paired_supported_questions": dict(counts),
        "cases": cases,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "compare"))
    for name in ("baseline", "original-test", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("model", "index", "qa", "corpus", "repair"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--fetch-k", type=int, default=50)
    parser.add_argument("--rrf-k", type=int, default=60)
    parser.add_argument("--bm25-k1", type=float, default=1.5)
    parser.add_argument("--bm25-b", type=float, default=0.75)
    parser.add_argument("--threads", type=int, default=4)
    opts = parser.parse_args()
    if opts.stage == "prepare":
        prepare(opts)
    else:
        compare(opts)
