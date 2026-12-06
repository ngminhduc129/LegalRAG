"""Run end-to-end retrieval + Qwen2.5-7B-Instruct generation (for Colab T4 GPU)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from uuid import uuid4

from legal_rag.corpus.build import _git_commit
from legal_rag.evaluation.retrieval import build_retriever
from legal_rag.generation.generator import QwenGenerator
from legal_rag.qa.schema import load_qa
from legal_rag.retrieval.chunks import fingerprint, load_chunks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--qa",
        type=Path,
        default=Path("data/qa/gold_retrieval.jsonl"),
        help="Path to QA JSONL",
    )
    parser.add_argument(
        "--chunks",
        type=Path,
        default=Path("data/chunks/docx_legal_v1/all_legal_aware.jsonl"),
        help="Path to chunks JSONL",
    )
    parser.add_argument(
        "--method",
        default="dense",
        choices=["bm25", "dense", "hybrid"],
        help="Retrieval method",
    )
    parser.add_argument(
        "--dense-index",
        type=Path,
        default=None,
        help="Prebuilt dense index (.pkl)",
    )
    parser.add_argument("--split", default="dev", help="Split to evaluate (dev | test | '')")
    parser.add_argument("--top-k", type=int, default=5, help="Number of chunks per query")
    parser.add_argument(
        "--model",
        default="Qwen/Qwen2.5-7B-Instruct",
        help="HuggingFace Qwen Instruct model ID",
    )
    parser.add_argument("--no-4bit", action="store_true", help="Disable 4-bit quantization")
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    parser.add_argument("--limit", type=int, default=0, help="Optional max queries (0 = all)")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory (defaults to output/generation/<run_id>)",
    )
    args = parser.parse_args()

    run_id = uuid4().hex
    out_dir = args.output_dir or Path("output/generation") / run_id
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"Output directory already exists and is non-empty: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    records = load_qa(args.qa, split=args.split or None)
    if args.limit > 0:
        records = records[: args.limit]
    chunks = load_chunks(args.chunks)

    retriever = build_retriever(
        method=args.method,
        dense_model="BAAI/bge-m3",
        chunks=chunks,
        dense_index_path=args.dense_index if args.method in {"dense", "hybrid"} else None,
    )
    if args.dense_index and args.method in {"dense", "hybrid"}:
        dense_index = retriever.index if args.method == "dense" else retriever.retriever.dense
        if fingerprint(dense_index.documents) != fingerprint(chunks):
            raise ValueError("Dense index content or metadata differs from the selected corpus")
    generator = QwenGenerator(
        model_name=args.model,
        load_in_4bit=not args.no_4bit,
        max_new_tokens=args.max_new_tokens,
    )

    predictions_path = out_dir / "predictions.jsonl"
    total_citations = 0
    grounded_citations = 0
    ungrounded_queries = 0

    with predictions_path.open("w", encoding="utf-8") as handle:
        for idx, record in enumerate(records, 1):
            hits = retriever.search(record.question, k=args.top_k)
            ctx_chunks = [chunk for _, _, chunk in hits]
            gen = generator.generate(record.question, ctx_chunks)

            total_citations += gen.citations["total_citations"]
            grounded_citations += len(gen.citations["grounded_citations"])
            if gen.citations["ungrounded_citations"]:
                ungrounded_queries += 1

            row = {
                "query_id": record.id,
                "question": record.question,
                "answer": gen.answer,
                "citations": gen.citations,
                "retrieved_chunk_ids": [c.get("chunk_id") for c in ctx_chunks],
            }
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            if idx % 10 == 0 or idx == len(records):
                print(f"[{idx}/{len(records)}] generated")

    summary = {
        "run_id": run_id,
        "num_queries": len(records),
        "total_citations": total_citations,
        "grounded_citations": grounded_citations,
        "citation_grounding_rate": (
            round(grounded_citations / total_citations, 4) if total_citations else 1.0
        ),
        "queries_with_ungrounded_citations": ungrounded_queries,
    }
    config = {
        "run_id": run_id,
        "git_commit": _git_commit(),
        "qa_path": str(args.qa),
        "chunks_path": str(args.chunks),
        "split": args.split or None,
        "method": args.method,
        "dense_index": str(args.dense_index) if args.dense_index and args.method in {"dense", "hybrid"} else None,
        "top_k": args.top_k,
        "model": args.model,
        "load_in_4bit": not args.no_4bit,
        "max_new_tokens": args.max_new_tokens,
        "temperature": 0.0,
        "seed": 42,
    }
    (out_dir / "metrics.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Wrote {out_dir}")


if __name__ == "__main__":
    main()
