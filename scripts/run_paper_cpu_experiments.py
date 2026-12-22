"""Run reproducible CPU-only experiments for the LegalRAG research paper.

Experiments executed into a fresh directory ``output/paper_experiments/<run_id>/``:
  - E-CH1: Build & audit 7 chunking configs across all 22 DOCX documents (from docx_legal_v1).
  - E-CH2: Fair BM25 chunking comparison (dev v1 & v2, article & clause levels, token budgets).
  - E-META: BM25 metadata-in-text ablation on legal_aware (content-only vs content+metadata).
  - E-TEST: All 4 retrievers (BM25, MiniLM, BGE-M3, Hybrid-RRF) on frozen 300-Q DOCX test set.
  - E-LEAK: Paired article-number hint ablation on 95 dev questions (all 4 retrievers).
  - E-HIER: docx_legal_v1 vs parser_docx_hierarchy_20261213_v2 (BM25, dev v1 & v2).
  - E-OOD: BM25 / Hybrid-RRF OOD separation (50 labor + 50 outside) & overflow truncation check.
  - E-ERR: Blinded 2-annotator human evaluation & error taxonomy packets (no fabricated labels).

Never modifies ``data/raw/``, never overwrites previous run directories, and records
SHA-256 checksums, git commit, package versions, and exact configs.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import pickle
import random
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from importlib.metadata import version as pkg_version

# Ensure local offline cache loads cleanly and deterministically.
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from legal_rag.chunking.legal_aware import (
    ArticleChunker,
    ClauseChunker,
    FixedSizeChunker,
    ParagraphChunker,
)
from legal_rag.corpus.registry import load_registry
from legal_rag.evaluation.retrieval import evaluate_retrieval, is_relevant
from legal_rag.qa.schema import QARecord, load_qa, normalize_article, normalize_clause
from legal_rag.retrieval.bm25 import BM25Index, TOKENIZER as BM25_TOKENIZER

SEED = 42
K_VALUES = (1, 3, 5, 10, 20)
RRF_K = 60
FETCH_K = 50
MINILM_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MINILM_REV = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
MINILM_MAX_LEN = 256
BGE_MODEL = "BAAI/bge-m3"
BGE_REV = "5617a9f61b028005a4858fdac845db406aefb181"
BGE_MAX_LEN = 512

CORPUS_V1_PATH = REPO_ROOT / "data/chunks/docx_legal_v1/all_legal_aware.jsonl"
CORPUS_V2_PATH = REPO_ROOT / "output/diagnostics/parser_docx_hierarchy_20261213_v2/all_legal_aware.jsonl"
HIERARCHY_CHECK_PATH = REPO_ROOT / "output/diagnostics/parser_docx_hierarchy_20261213_v2/hierarchy_check.json"
DEV_V1_PATH = REPO_ROOT / "data/qa/dev_no_article_numbers_20261203.jsonl"
DEV_V2_PATH = REPO_ROOT / "data/qa/dev_docx_v2_20261208.jsonl"
GOLD_QA_PATH = REPO_ROOT / "data/qa/gold_retrieval.jsonl"
MINILM_PKL_PATH = REPO_ROOT / "output/embeddings/docx_t4_20261206_173353_43588f5c/minilm.pkl"
BGE_PKL_PATH = REPO_ROOT / "output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl"
SCOPE_QUESTIONS_PATH = REPO_ROOT / "output/retrieval/bge_docx_scope_ae1d0446/questions.json"
SCOPE_PREDS_PATH = REPO_ROOT / "output/diagnostics/scope_abc_4229c317/results/scope_predictions.jsonl"
SCOPE_TOP1_PATH = REPO_ROOT / "output/diagnostics/scope_abc_4229c317/top1.json"
QWEN_DEV_PREDS_PATH = REPO_ROOT / "output/diagnostics/docx_full_9f23cb/dev/dev_predictions.jsonl"
QWEN_DEV_AUDIT_PATH = REPO_ROOT / "output/diagnostics/docx_full_9f23cb/dev/dev_citation_audit.jsonl"
QWEN_DOCX_RETR_PATH = REPO_ROOT / "output/diagnostics/docx_full_9f23cb/retrieval.json"

CROSS_REF_RE = re.compile(
    r"(?:khoản\s+(\d+)\s+)?[Đđ]iều\s+(\d+)(?:\s+(?:Nghị định|Thông tư|Bộ luật|Luật))?",
    re.UNICODE,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl_gz(path: Path, rows: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")


def format_metadata_text(chunk: Dict[str, Any]) -> str:
    """Exact same hierarchy prefix template as output/diagnostics/docx_full_9f23cb/retrieve.py."""
    parts = [
        str(chunk[k])
        for k in ("chapter", "section", "article", "article_title")
        if chunk.get(k)
    ]
    if chunk.get("clause"):
        parts.append(f"Khoản {chunk['clause']}")
    if chunk.get("point"):
        parts.append(f"Điểm {chunk['point']}")
    parts.append(chunk.get("content", ""))
    return nfc(" ".join(parts))


def wilson_ci(hits: int, n: int, z: float = 1.959963984540054) -> List[float]:
    if n == 0:
        return [0.0, 0.0]
    p = hits / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def exact_mcnemar_p(b: int, c: int) -> float:
    """Two-sided exact binomial McNemar p-value for discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Use log-sum-exp friendly exact math.comb for small n
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def paired_hit_stats(vec_a: Sequence[int], vec_b: Sequence[int]) -> Dict[str, Any]:
    assert len(vec_a) == len(vec_b)
    n = len(vec_a)
    only_a = sum(1 for a, b in zip(vec_a, vec_b) if a and not b)
    only_b = sum(1 for a, b in zip(vec_a, vec_b) if b and not a)
    both = sum(1 for a, b in zip(vec_a, vec_b) if a and b)
    neither = sum(1 for a, b in zip(vec_a, vec_b) if not a and not b)
    hits_a = sum(vec_a)
    hits_b = sum(vec_b)
    return {
        "n": n,
        "hits_a": hits_a,
        "hits_b": hits_b,
        "rate_a": round(hits_a / n, 4) if n else 0.0,
        "rate_b": round(hits_b / n, 4) if n else 0.0,
        "delta_b_minus_a": round((hits_b - hits_a) / n, 4) if n else 0.0,
        "only_a": only_a,
        "only_b": only_b,
        "both": both,
        "neither": neither,
        "exact_mcnemar_p": round(exact_mcnemar_p(only_a, only_b), 8),
    }


def rrf_fuse(rank_a: Sequence[str], rank_b: Sequence[str], k_rrf: int = RRF_K, top_n: int = 20) -> List[str]:
    scores: Counter[str] = Counter()
    for ranking in (rank_a, rank_b):
        for rank, cid in enumerate(ranking, 1):
            scores[cid] += 1.0 / (k_rrf + rank)
    return [cid for cid, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:top_n]]


def build_bm25_index(chunks: Sequence[Dict[str, Any]], include_metadata: bool = False) -> BM25Index:
    docs = []
    for c in chunks:
        text = format_metadata_text(c) if include_metadata else nfc(c.get("content", ""))
        docs.append({**c, "content": text})
    idx = BM25Index(k1=1.5, b=0.75)
    idx.add_documents(docs)
    return idx


class RankingRetriever:
    """Adapter around precomputed chunk rankings for evaluate_retrieval."""

    def __init__(self, rankings_by_q: Dict[str, List[Tuple[str, float]]], by_id: Dict[str, Dict[str, Any]]):
        self.rankings_by_q = rankings_by_q
        self.by_id = by_id

    def search(self, query: str, k: int = 10):
        return [(cid, score, self.by_id[cid]) for cid, score in self.rankings_by_q[query][:k]]


def evaluate_from_rankings(
    records: Sequence[QARecord],
    rankings: Dict[str, List[str]],
    by_id: Dict[str, Dict[str, Any]],
    level: str,
    bge_token_len_by_id: Optional[Dict[str, int]] = None,
    k_values: Sequence[int] = K_VALUES,
) -> Dict[str, Any]:
    hits_by_k = {k: [] for k in k_values}
    single_art_hits_at_5 = []
    mrr10_list = []
    top5_words = []
    top5_chars = []
    top5_bge_tokens = []
    ref_found = {k: 0 for k in k_values}
    total_refs = sum(len(r.relevant) for r in records)
    ndcg_sum = {k: 0.0 for k in k_values}

    def dcg(rels: Sequence[int]) -> float:
        return sum(rel / math.log2(i + 2) for i, rel in enumerate(rels))

    for rec in records:
        ranked_ids = rankings[rec.id]
        ranked_chunks = [by_id[cid] for cid in ranked_ids]
        rels = [1 if is_relevant(c, rec.relevant, level) else 0 for c in ranked_chunks]

        first_10 = next((i + 1 for i, r in enumerate(rels[:10]) if r), None)
        mrr10_list.append(1.0 / first_10 if first_10 else 0.0)

        for k in k_values:
            hits_by_k[k].append(1 if any(rels[:k]) else 0)
            found = set()
            for ref in rec.relevant:
                if any(is_relevant(c, [ref], level) for c in ranked_chunks[:k]):
                    found.add((ref.document_id, ref.article, ref.clause, ref.evidence_chunk_ids))
            ref_found[k] += len(found)
            ideal = sorted(rels, reverse=True)[:k]
            idcg = dcg(ideal)
            ndcg_sum[k] += dcg(rels[:k]) / idcg if idcg > 0 else 0.0

        top5 = ranked_chunks[:5]
        # Strict single-article hit: chunk matches AND covers only 1 unique article (or has article != None)
        sa_hit = any(
            rel and (c.get("article") is not None or len(c.get("articles") or []) <= 1)
            for rel, c in zip(rels[:5], top5)
        )
        single_art_hits_at_5.append(1 if sa_hit else 0)
        top5_words.append(sum(len((c.get("content") or "").split()) for c in top5))
        top5_chars.append(sum(len(c.get("content") or "") for c in top5))
        if bge_token_len_by_id is not None:
            top5_bge_tokens.append(sum(bge_token_len_by_id[c["chunk_id"]] for c in top5))

    n = len(records)
    return {
        "n": n,
        "level": level,
        "total_gold_refs": total_refs,
        "hit_at_k": {
            str(k): {
                "hits": sum(hits_by_k[k]),
                "rate": round(sum(hits_by_k[k]) / n, 4),
                "wilson_95": wilson_ci(sum(hits_by_k[k]), n),
            }
            for k in k_values
        },
        "ref_recall_at_k": {str(k): round(ref_found[k] / total_refs, 4) if total_refs else 0.0 for k in k_values},
        "ndcg_at_k": {str(k): round(ndcg_sum[k] / n, 4) if n else 0.0 for k in k_values},
        "mrr_at_10": round(sum(mrr10_list) / n, 4) if n else 0.0,
        "single_article_hit_at_5": {
            "hits": sum(single_art_hits_at_5),
            "rate": round(sum(single_art_hits_at_5) / n, 4),
            "wilson_95": wilson_ci(sum(single_art_hits_at_5), n),
        },
        "avg_top5_words": round(float(np.mean(top5_words)), 1),
        "avg_top5_chars": round(float(np.mean(top5_chars)), 1),
        "avg_top5_bge_tokens": round(float(np.mean(top5_bge_tokens)), 1) if top5_bge_tokens else None,
        "hit_vectors": {str(k): hits_by_k[k] for k in k_values},
    }


def load_hf_tokenizers():
    from transformers import AutoTokenizer

    mini_tok = AutoTokenizer.from_pretrained(MINILM_MODEL, revision=MINILM_REV, local_files_only=True)
    bge_tok = AutoTokenizer.from_pretrained(BGE_MODEL, revision=BGE_REV, local_files_only=True)
    return mini_tok, bge_tok


def compute_token_lengths(tok, texts: Sequence[str], batch_size: int = 256) -> List[int]:
    lengths: List[int] = []
    for i in range(0, len(texts), batch_size):
        batch = list(texts[i : i + batch_size])
        out = tok(batch, truncation=False, return_length=True, verbose=False)
        lengths.extend(int(x) for x in out["length"])
    return lengths


def audit_chunks(
    strategy: str,
    chunks: Sequence[Dict[str, Any]],
    mini_tok,
    bge_tok,
    all_article_keys: set,
    all_clause_keys: set,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    contents = [nfc(c.get("content", "")) for c in chunks]
    words = [len(t.split()) for t in contents]
    chars = [len(t) for t in contents]
    # Exact token lengths using content-only (consistent across fixed/paragraph/legal_aware)
    # and also check metadata-prefixed length for BGE/MiniLM where applicable.
    mini_lens = compute_token_lengths(mini_tok, contents)
    bge_lens = compute_token_lengths(bge_tok, contents)
    bge_len_map = {c["chunk_id"]: ln for c, ln in zip(chunks, bge_lens)}

    norm_contents = [re.sub(r"\s+", " ", t.strip().casefold()) for t in contents]
    dup_content = len(norm_contents) - len(set(norm_contents))

    ids = [c["chunk_id"] for c in chunks]
    dup_ids = len(ids) - len(set(ids))
    empty_count = sum(1 for t in contents if not t.strip())

    # Cross-reference audit: check "khoản X Điều Y" or "Điều Y" references inside each chunk
    total_refs = 0
    resolved_same_doc = 0
    multi_article_chunks = 0
    missing_hierarchy = 0
    struct_keys = []
    for c, txt in zip(chunks, contents):
        arts = c.get("articles")
        if arts is not None:
            if len(arts) > 1:
                multi_article_chunks += 1
        elif c.get("article") is None and c.get("chunk_type") not in ("preamble", "chapter_intro", "appendix"):
            missing_hierarchy += 1
        if strategy == "legal_aware":
            struct_keys.append((
                c.get("document_id"),
                c.get("article"),
                c.get("clause"),
                c.get("point"),
                c.get("chunk_type"),
            ))
        doc_id = c.get("document_id")
        for m in CROSS_REF_RE.finditer(txt):
            clause_num, art_num = m.group(1), m.group(2)
            total_refs += 1
            if clause_num:
                if (doc_id, art_num, clause_num) in all_clause_keys or (doc_id, art_num) in all_article_keys:
                    resolved_same_doc += 1
            else:
                if (doc_id, art_num) in all_article_keys:
                    resolved_same_doc += 1

    # Duplicate structure key (only meaningful when single chunk per structure unit)
    dup_struct_keys = len(struct_keys) - len(set(struct_keys)) if struct_keys else None

    def pct(arr: Sequence[int]) -> Dict[str, Any]:
        if not arr:
            return {"mean": 0, "p50": 0, "p95": 0, "p99": 0, "max": 0}
        return {
            "mean": round(float(np.mean(arr)), 1),
            "p50": round(float(np.percentile(arr, 50)), 1),
            "p95": round(float(np.percentile(arr, 95)), 1),
            "p99": round(float(np.percentile(arr, 99)), 1),
            "max": int(np.max(arr)),
        }

    stats = {
        "strategy": strategy,
        "num_chunks": len(chunks),
        "empty_chunks": empty_count,
        "dup_chunk_ids": dup_ids,
        "dup_normalized_content": dup_content,
        "dup_structure_keys": dup_struct_keys,
        "missing_hierarchy": missing_hierarchy,
        "multi_article_chunks": multi_article_chunks,
        "multi_article_pct": round(100.0 * multi_article_chunks / len(chunks), 2) if chunks else 0.0,
        "words": pct(words),
        "chars": pct(chars),
        "minilm_tokens_content": pct(mini_lens),
        "minilm_over_256": sum(1 for x in mini_lens if x > MINILM_MAX_LEN),
        "minilm_over_256_pct": round(100.0 * sum(1 for x in mini_lens if x > MINILM_MAX_LEN) / len(mini_lens), 2) if mini_lens else 0.0,
        "bge_tokens_content": pct(bge_lens),
        "bge_over_512": sum(1 for x in bge_lens if x > BGE_MAX_LEN),
        "bge_over_512_pct": round(100.0 * sum(1 for x in bge_lens if x > BGE_MAX_LEN) / len(bge_lens), 2) if bge_lens else 0.0,
        "cross_refs_found": total_refs,
        "cross_refs_resolved_same_doc": resolved_same_doc,
        "cross_refs_resolved_pct": round(100.0 * resolved_same_doc / total_refs, 2) if total_refs else 0.0,
    }
    return stats, bge_len_map


def build_chunk_strategies(elig_chunks: Sequence[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Derive 7 chunking strategies from the exact same eligible docx_legal_v1 records."""
    reg = load_registry()
    doc_meta = {d.document_id: d for d in reg.documents}
    by_doc: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for c in elig_chunks:
        by_doc[c["document_id"]].append(c)

    strategies: Dict[str, List[Dict[str, Any]]] = {
        "legal_aware": list(elig_chunks),
        "clause": [],
        "article": [],
        "paragraph": [],
        "fixed_300": [],
        "fixed_500": [],
        "fixed_800": [],
    }

    for doc_id, doc_chunks in by_doc.items():
        meta = doc_meta[doc_id]
        strategies["fixed_300"].extend(FixedSizeChunker(300, 60, meta).chunk(doc_chunks))
        strategies["fixed_500"].extend(FixedSizeChunker(500, 100, meta).chunk(doc_chunks))
        strategies["fixed_800"].extend(FixedSizeChunker(800, 160, meta).chunk(doc_chunks))
        strategies["paragraph"].extend(ParagraphChunker(meta).chunk(doc_chunks))
        strategies["article"].extend(ArticleChunker(meta).chunk(doc_chunks))
        strategies["clause"].extend(ClauseChunker(meta).chunk(doc_chunks))

    return strategies


def dense_search_all(
    questions: Sequence[str],
    model_name: str,
    revision: str,
    max_length: int,
    pkl_path: Path,
    expected_ids: Sequence[str],
    top_k: int = FETCH_K,
) -> Tuple[List[List[str]], List[List[float]]]:
    from sentence_transformers import SentenceTransformer

    idx = pickle.loads(pkl_path.read_bytes())
    assert idx["doc_ids"] == list(expected_ids), f"ID mismatch in {pkl_path}"
    vectors = np.asarray(idx["embeddings"], dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1)
    assert np.isfinite(vectors).all() and np.allclose(norms, 1.0, atol=1e-5)

    model = SentenceTransformer(model_name, revision=revision, device="cpu", local_files_only=True)
    model.max_seq_length = max_length
    q_vecs = model.encode(
        [nfc(q) for q in questions],
        normalize_embeddings=True,
        batch_size=8,
        show_progress_bar=False,
        convert_to_numpy=True,
    )
    sims = q_vecs @ vectors.T
    order = np.argsort(-sims, axis=1, kind="stable")[:, :top_k]
    ranked_ids = [[expected_ids[i] for i in row] for row in order]
    ranked_scores = [[float(sims[r, i]) for i in row] for r, row in enumerate(order)]
    return ranked_ids, ranked_scores


def make_hinted_question(rec: QARecord, doc_names: Dict[str, str]) -> str:
    """Deterministically prepend document + primary article hint without changing question semantics."""
    ref = rec.relevant[0]
    dname = doc_names.get(ref.document_id, ref.document_id)
    q = rec.question.strip()
    return nfc(f"Theo Điều {ref.article} của {dname}, {q}")


def roc_auc_binary(pos_scores: Sequence[float], neg_scores: Sequence[float]) -> float:
    """Mann-Whitney U exact AUC (1.0 = perfect separation)."""
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return round(wins / (len(pos_scores) * len(neg_scores)), 4) if pos_scores and neg_scores else 0.0


def export_human_eval_packet(out_dir: Path, by_id: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Create blinded 2-annotator CSV packets + guideline (NO fabricated human scores)."""
    pkt_dir = out_dir / "human_eval_packet"
    pkt_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    preds = {r["query_id"]: r for r in read_jsonl(QWEN_DEV_PREDS_PATH)}
    audits = {r["query_id"]: r for r in read_jsonl(QWEN_DEV_AUDIT_PATH)}
    qids = sorted(preds.keys())
    rng.shuffle(qids)

    # Round 1: retrieval sufficiency ONLY (blind to Qwen answer and gold labels)
    r1_path = pkt_dir / "round1_retrieval_blind.csv"
    with r1_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "item_id", "query_id", "question", "top5_sources_text",
            "context_sufficiency",  # sufficient / partial / insufficient
            "needed_chunk_ids",
            "missing_condition_or_exception",
            "notes",
        ])
        for i, qid in enumerate(qids, 1):
            p = preds[qid]
            srcs = []
            for rank, cid in enumerate(p["chunk_ids"], 1):
                c = by_id[cid]
                loc = f"{c.get('document_id')} | {c.get('article')} | K.{c.get('clause')} | Đ.{c.get('point')}"
                srcs.append(f"[S{rank}: {cid} | {loc}]\n{c.get('content','')}")
            w.writerow([f"R1-{i:03d}", qid, p["question"], "\n\n---\n\n".join(srcs), "", "", "", ""])

    # Round 2: end-to-end generation + citation audit (blind to gold labels & NLI labels)
    r2_path = pkt_dir / "round2_generation_blind.csv"
    with r2_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "item_id", "query_id", "question", "system_outcome", "screened_answer",
            "all_generated_claims_json", "top5_chunk_ids",
            "answer_correctness_1_5", "completeness_1_5", "clarity_1_5",
            "total_legal_claims", "unsupported_legal_claims",
            "citations_correct", "citations_partial", "citations_incorrect",
            "primary_error_code", "notes",
        ])
        for i, qid in enumerate(qids, 1):
            p = preds[qid]
            a = audits[qid]
            blind_claims = [
                {"source": c.get("source"), "document_id": c.get("cited_document_id"),
                 "text": c.get("text"), "quote": c.get("quote")}
                for c in (a.get("claims") or [])
            ]
            w.writerow([
                f"R2-{i:03d}", qid, p["question"], p["outcome"], a.get("screened_answer", ""),
                json.dumps(blind_claims, ensure_ascii=False),
                ";".join(p["chunk_ids"]),
                "", "", "", "", "", "", "", "", "", "",
            ])

    # Error taxonomy sheet: all dev items that failed end-to-end auto-support
    err_path = pkt_dir / "error_taxonomy_candidates.csv"
    err_count = 0
    with err_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "query_id", "question", "outcome", "claim_statuses", "primary_error_code",
            "secondary_error_code", "reviewer_notes",
        ])
        for qid in sorted(preds.keys()):
            p = preds[qid]
            a = audits[qid]
            statuses = [c.get("status") for c in (a.get("claims") or [])]
            has_sup = any(s == "automated_support" for s in statuses)
            if not has_sup or any(s != "automated_support" for s in statuses):
                err_count += 1
                w.writerow([
                    qid, p["question"], p["outcome"],
                    ";".join(str(s) for s in statuses) if statuses else "none",
                    "", "", "",
                ])

    guideline = """# Blinded Two-Annotator Human Evaluation Protocol

> **Status: PENDING HUMAN ANNOTATION (`TBD`).** Do NOT fabricate scores.

## Setup
- Two independent annotators with Vietnamese labor-law familiarity annotate **without** viewing gold labels or each other's sheets.
- Complete **Round 1** (`round1_retrieval_blind.csv`) **before** opening **Round 2** (`round2_generation_blind.csv`).
- After both annotators finish, copy their filled CSVs as `annotator_a.csv` and `annotator_b.csv` and run:
  `python scripts/score_human_eval.py --round1-a ... --round1-b ... --round2-a ... --round2-b ...`

## Round 1 Rubric (Retrieval Sufficiency)
- `sufficient`: Top-5 contains all provisions needed (subject, condition, exception, penalty/timeline) to answer correctly.
- `partial`: Top-5 contains core provision but misses key condition, exception, or cross-referenced clause.
- `insufficient`: Top-5 lacks the legal basis to answer the question.

## Round 2 Rubric (Answer & Citation Quality)
- `answer_correctness_1_5`: 1 = legally wrong, 3 = partly right / minor error, 5 = fully accurate.
- `completeness_1_5`: 1 = misses answer, 3 = omits key exception/condition, 5 = complete.
- `clarity_1_5`: 1 = unclear/malformed, 5 = concise, clear Vietnamese legal register.
- **Hallucination rate** = `sum(unsupported_legal_claims) / sum(total_legal_claims)`.
- **Citation accuracy**: count citations that truly support the claim (`citations_correct`), partially support (`citations_partial`), or do not support (`citations_incorrect`).

## Error Codes (`ER01`–`ER10`)
- `ER01`: Retrieval failure (gold provision missing from top-5)
- `ER02`: Source/OCR extraction corruption
- `ER03`: Chunking boundary / missing `clause_intro` parent context
- `ER04`: Legal version / validity error (repealed, amended, or unknown status)
- `ER05`: Cross-reference failure (requires another Article/document)
- `ER06`: Citation mismatch (`wrong_document` or `source_outside_context`)
- `ER07`: Unsupported claim / hallucination
- `ER08`: Incomplete answer (misses condition/exception)
- `ER09`: Ambiguous / underspecified query
- `ER10`: Format / JSON parse or context overflow error
"""
    (pkt_dir / "ANNOTATION_GUIDELINE.md").write_text(guideline, encoding="utf-8")

    return {
        "round1_items": len(qids),
        "round2_items": len(qids),
        "error_candidate_items": err_count,
        "status": "pending_human_annotation",
        "files": [
            str(r1_path.relative_to(REPO_ROOT)),
            str(r2_path.relative_to(REPO_ROOT)),
            str(err_path.relative_to(REPO_ROOT)),
            str((pkt_dir / "ANNOTATION_GUIDELINE.md").relative_to(REPO_ROOT)),
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", default="paper_cpu_20261222_v1")
    parser.add_argument("--output-root", type=Path, default=REPO_ROOT / "output/paper_experiments")
    parser.add_argument("--skip-dense-test", action="store_true")
    parser.add_argument("--save-chunks", action="store_true", default=True)
    args = parser.parse_args()

    out_dir = args.output_root / args.run_id
    if out_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing run dir: {out_dir}")
    out_dir.mkdir(parents=True)

    t0 = time.time()
    log_lines: List[str] = []

    def log(msg: str) -> None:
        line = f"[{time.time() - t0:6.1f}s] {msg}"
        print(line, flush=True)
        log_lines.append(line)

    log(f"Starting run_id={args.run_id} commit={git_commit()}")

    # Input checksums
    input_files = {
        "corpus_v1": CORPUS_V1_PATH,
        "corpus_v2": CORPUS_V2_PATH,
        "hierarchy_check": HIERARCHY_CHECK_PATH,
        "dev_v1": DEV_V1_PATH,
        "dev_v2": DEV_V2_PATH,
        "gold_qa": GOLD_QA_PATH,
        "minilm_pkl": MINILM_PKL_PATH,
        "bge_pkl": BGE_PKL_PATH,
        "scope_questions": SCOPE_QUESTIONS_PATH,
    }
    checksums = {k: sha256_file(p) for k, p in input_files.items()}

    # Load corpus & QA
    all_v1 = read_jsonl(CORPUS_V1_PATH)
    elig_v1 = [c for c in all_v1 if c.get("retrieval_eligible", True)]
    v1_ids = [c["chunk_id"] for c in elig_v1]
    v1_by_id = {c["chunk_id"]: c for c in elig_v1}
    assert len(elig_v1) == 5439

    dev_v1 = load_qa(DEV_V1_PATH)
    dev_v2 = load_qa(DEV_V2_PATH)
    test_300 = load_qa(GOLD_QA_PATH, split="test")
    assert len(dev_v1) == 95 and len(dev_v2) == 95 and len(test_300) == 300

    # Verify zero overlap between dev and test questions
    def qnorm(s: str) -> str:
        return re.sub(r"\s+", " ", nfc(s).casefold().strip())

    overlap = {qnorm(r.question) for r in dev_v1} & {qnorm(r.question) for r in test_300}
    assert len(overlap) == 0, f"Dev/test overlap detected: {overlap}"

    reg = load_registry()
    doc_names = {d.document_id: d.document_name for d in reg.documents}

    all_article_keys = {
        (c["document_id"], normalize_article(c.get("article")))
        for c in elig_v1
        if normalize_article(c.get("article")) is not None
    }
    all_clause_keys = {
        (c["document_id"], normalize_article(c.get("article")), normalize_clause(c.get("clause")))
        for c in elig_v1
        if normalize_article(c.get("article")) is not None and normalize_clause(c.get("clause")) is not None
    }

    log("Loading HF tokenizers (offline cache)...")
    mini_tok, bge_tok = load_hf_tokenizers()

    # =========================================================
    # E-CH1: Build & audit 7 chunking configs across all 22 docs
    # =========================================================
    log("E-CH1: Building 7 chunking strategies from docx_legal_v1 (5,439 eligible chunks)...")
    strategies = build_chunk_strategies(elig_v1)
    chunk_pack_dir = out_dir / "chunks_pack"
    e_ch1: Dict[str, Any] = {}
    bge_len_maps: Dict[str, Dict[str, int]] = {}
    chunk_pack_hashes: Dict[str, str] = {}

    for sname, schunks in strategies.items():
        stats, bge_lmap = audit_chunks(sname, schunks, mini_tok, bge_tok, all_article_keys, all_clause_keys)
        e_ch1[sname] = stats
        bge_len_maps[sname] = bge_lmap
        if args.save_chunks:
            gz_path = chunk_pack_dir / f"{sname}.jsonl.gz"
            write_jsonl_gz(gz_path, schunks)
            chunk_pack_hashes[sname] = sha256_file(gz_path)
        log(
            f"  {sname}: n={stats['num_chunks']}, multi_art={stats['multi_article_pct']}%, "
            f"words_p50={stats['words']['p50']}, bge_over512={stats['bge_over_512']}"
        )

    # =========================================================
    # E-CH2: Fair BM25 chunking comparison (dev v1 & v2, article & clause)
    # =========================================================
    log("E-CH2: Running BM25 chunking comparison (content-only, NFC, underthesea)...")
    e_ch2: Dict[str, Any] = {"by_strategy": {}, "mcnemar_vs_legal_aware": {}}
    bm25_v1_rankings_content: Dict[str, List[str]] = {}
    bm25_v1_idx: Optional[BM25Index] = None

    for sname, schunks in strategies.items():
        bm = build_bm25_index(schunks, include_metadata=False)
        sby_id = {c["chunk_id"]: c for c in schunks}
        ranks_v1 = {r.id: [x[0] for x in bm.search(nfc(r.question), FETCH_K)] for r in dev_v1}
        ranks_v2 = {r.id: [x[0] for x in bm.search(nfc(r.question), FETCH_K)] for r in dev_v2}
        if sname == "legal_aware":
            bm25_v1_idx = bm
            bm25_v1_rankings_content = ranks_v1

        res = {
            "dev_v1_article": evaluate_from_rankings(dev_v1, ranks_v1, sby_id, "article", bge_len_maps[sname]),
            "dev_v1_clause": evaluate_from_rankings(dev_v1, ranks_v1, sby_id, "clause", bge_len_maps[sname]),
            "dev_v2_article": evaluate_from_rankings(dev_v2, ranks_v2, sby_id, "article", bge_len_maps[sname]),
            "dev_v2_clause": evaluate_from_rankings(dev_v2, ranks_v2, sby_id, "clause", bge_len_maps[sname]),
        }
        e_ch2["by_strategy"][sname] = res
        log(
            f"  BM25 {sname:11s} | v1 art H@5={res['dev_v1_article']['hit_at_k']['5']['hits']}/95 "
            f"MRR@10={res['dev_v1_article']['mrr_at_10']:.4f} "
            f"avgW={res['dev_v1_article']['avg_top5_words']} | "
            f"v2 art H@5={res['dev_v2_article']['hit_at_k']['5']['hits']}/95 "
            f"cls H@5={res['dev_v2_clause']['hit_at_k']['5']['hits']}/95"
        )

    for sname in strategies:
        if sname == "legal_aware":
            continue
        e_ch2["mcnemar_vs_legal_aware"][sname] = {
            split_key: paired_hit_stats(
                e_ch2["by_strategy"]["legal_aware"][split_key]["hit_vectors"]["5"],
                e_ch2["by_strategy"][sname][split_key]["hit_vectors"]["5"],
            )
            for split_key in ("dev_v1_article", "dev_v1_clause", "dev_v2_article", "dev_v2_clause")
        }

    # =========================================================
    # E-META: BM25 metadata-in-text ablation on legal_aware
    # =========================================================
    log("E-META: Running BM25 content-only vs content+metadata ablation on legal_aware...")
    bm25_meta_idx = build_bm25_index(elig_v1, include_metadata=True)
    ranks_meta_v1 = {r.id: [x[0] for x in bm25_meta_idx.search(nfc(r.question), FETCH_K)] for r in dev_v1}
    ranks_meta_v2 = {r.id: [x[0] for x in bm25_meta_idx.search(nfc(r.question), FETCH_K)] for r in dev_v2}
    meta_eval = {
        "dev_v1_article": evaluate_from_rankings(dev_v1, ranks_meta_v1, v1_by_id, "article", bge_len_maps["legal_aware"]),
        "dev_v1_clause": evaluate_from_rankings(dev_v1, ranks_meta_v1, v1_by_id, "clause", bge_len_maps["legal_aware"]),
        "dev_v2_article": evaluate_from_rankings(dev_v2, ranks_meta_v2, v1_by_id, "article", bge_len_maps["legal_aware"]),
        "dev_v2_clause": evaluate_from_rankings(dev_v2, ranks_meta_v2, v1_by_id, "clause", bge_len_maps["legal_aware"]),
    }
    e_meta = {
        "content_only": e_ch2["by_strategy"]["legal_aware"],
        "content_plus_metadata": meta_eval,
        "paired_at_5": {
            sk: paired_hit_stats(
                e_ch2["by_strategy"]["legal_aware"][sk]["hit_vectors"]["5"],
                meta_eval[sk]["hit_vectors"]["5"],
            )
            for sk in ("dev_v1_article", "dev_v1_clause", "dev_v2_article", "dev_v2_clause")
        },
    }
    log(
        f"  BM25 +meta | v1 art H@5={meta_eval['dev_v1_article']['hit_at_k']['5']['hits']}/95 "
        f"MRR@10={meta_eval['dev_v1_article']['mrr_at_10']:.4f} | "
        f"v2 art H@5={meta_eval['dev_v2_article']['hit_at_k']['5']['hits']}/95"
    )

    # =========================================================
    # E-HIER: docx_legal_v1 vs parser_docx_hierarchy_20261213_v2
    # =========================================================
    log("E-HIER: Comparing docx_legal_v1 vs parser_docx_hierarchy_20261213_v2 (BM25)...")
    all_v2 = read_jsonl(CORPUS_V2_PATH)
    elig_v2 = [c for c in all_v2 if c.get("retrieval_eligible", True)]
    v2_by_id = {c["chunk_id"]: c for c in elig_v2}
    hcheck = json.loads(HIERARCHY_CHECK_PATH.read_text(encoding="utf-8"))
    app_map = hcheck["new"]["appendix_gold_rows"]  # {"D091": "tt_19_2021_appendix_..."}

    # Adapt dev_v2 appendix evidence_chunk_ids for v2 corpus (explicitly logged)
    dev_v2_for_v2corpus: List[QARecord] = []
    from legal_rag.qa.schema import RelevantRef

    for rec in dev_v2:
        new_refs = []
        raw_match = [r for r in read_jsonl(DEV_V2_PATH) if r["id"] == rec.id][0]
        acode = raw_match.get("audit_code")
        for ref in rec.relevant:
            if ref.evidence_chunk_ids and acode in app_map:
                new_refs.append(
                    RelevantRef(ref.document_id, ref.article, ref.clause, (app_map[acode],))
                )
            else:
                new_refs.append(ref)
        dev_v2_for_v2corpus.append(
            QARecord(rec.id, rec.question, new_refs, rec.split, rec.question_type, rec.mentions_article_number, rec.reference_answer, rec.notes)
        )

    bm25_v2corpus = build_bm25_index(elig_v2, include_metadata=False)
    r_v2c_dev1 = {r.id: [x[0] for x in bm25_v2corpus.search(nfc(r.question), FETCH_K)] for r in dev_v1}
    r_v2c_dev2 = {r.id: [x[0] for x in bm25_v2corpus.search(nfc(r.question), FETCH_K)] for r in dev_v2_for_v2corpus}

    # Note: v2 removes TT19 appendix chunks from eligible corpus? Check presence
    v2_appendix_present = {
        acode: (cid in v2_by_id) for acode, cid in app_map.items()
    }
    e_hier = {
        "v1_eligible": len(elig_v1),
        "v2_eligible": len(elig_v2),
        "v2_appendix_gold_present_in_eligible": v2_appendix_present,
        "v1_results": {
            "dev_v1_article": e_ch2["by_strategy"]["legal_aware"]["dev_v1_article"],
            "dev_v2_article": e_ch2["by_strategy"]["legal_aware"]["dev_v2_article"],
            "dev_v2_clause": e_ch2["by_strategy"]["legal_aware"]["dev_v2_clause"],
        },
        "v2_results": {
            "dev_v1_article": evaluate_from_rankings(dev_v1, r_v2c_dev1, v2_by_id, "article"),
            "dev_v2_article": evaluate_from_rankings(dev_v2_for_v2corpus, r_v2c_dev2, v2_by_id, "article"),
            "dev_v2_clause": evaluate_from_rankings(dev_v2_for_v2corpus, r_v2c_dev2, v2_by_id, "clause"),
        },
        "note": "In v2, TT19 appendix chunks were separated into 7 appendix chunks (retrieval_eligible=false); checked explicitly in v2_appendix_gold_present_in_eligible.",
    }
    log(
        f"  v2 BM25 | v1 art H@5={e_hier['v2_results']['dev_v1_article']['hit_at_k']['5']['hits']}/95 | "
        f"v2 art H@5={e_hier['v2_results']['dev_v2_article']['hit_at_k']['5']['hits']}/95 | "
        f"app_elig={v2_appendix_present}"
    )

    # =========================================================
    # E-OOD: BM25 + BGE-M3 + RRF OOD separation & overflow mitigation
    # =========================================================
    log("E-OOD: Evaluating BM25 & RRF on 50 labor + 50 outside scope set...")
    scope_qs = json.loads(SCOPE_QUESTIONS_PATH.read_text(encoding="utf-8"))
    labor_qs = [q for q in scope_qs if q.get("group") == "labor" or q.get("relevant")]
    outside_qs = [q for q in scope_qs if q not in labor_qs]
    if not outside_qs:
        # Infer by prefix L/O
        labor_qs = [q for q in scope_qs if str(q.get("id", "")).startswith("L")]
        outside_qs = [q for q in scope_qs if str(q.get("id", "")).startswith("O")]

    def bm25_top1_scores(qs):
        out = []
        for q in qs:
            res = bm25_v1_idx.search(nfc(q["question"]), 5)
            out.append(float(res[0][1]) if res else 0.0)
        return out

    bm25_labor_s = bm25_top1_scores(labor_qs)
    bm25_out_s = bm25_top1_scores(outside_qs)

    def summarize_scores(arr: Sequence[float]) -> Dict[str, float]:
        return {
            "min": round(float(np.min(arr)), 4),
            "p25": round(float(np.percentile(arr, 25)), 4),
            "median": round(float(np.median(arr)), 4),
            "p75": round(float(np.percentile(arr, 75)), 4),
            "max": round(float(np.max(arr)), 4),
        }

    # Check BM25 giant chunk frequency in top-5 of OOD vs labor
    giant_id = "tt_11_2020_điều_3_4_none_clause"
    giant_labor = sum(giant_id in [x[0] for x in bm25_v1_idx.search(nfc(q["question"]), 5)] for q in labor_qs)
    giant_outside = sum(giant_id in [x[0] for x in bm25_v1_idx.search(nfc(q["question"]), 5)] for q in outside_qs)

    # BGE-M3 top-1 distribution from saved scope_abc_4229c317/top1.json (if present)
    bge_ood_auc = None
    if SCOPE_TOP1_PATH.exists():
        t1 = json.loads(SCOPE_TOP1_PATH.read_text(encoding="utf-8"))
        if isinstance(t1, list):
            lab_sc = [r["top1"]["score"] for r in t1 if r.get("group") == "labor"]
            out_sc = [r["top1"]["score"] for r in t1 if r.get("group") == "outside"]
            if lab_sc and out_sc:
                bge_ood_auc = roc_auc_binary(lab_sc, out_sc)
        elif isinstance(t1, dict) and "labor" in t1 and "outside" in t1:
            bge_ood_auc = roc_auc_binary(t1["labor"], t1["outside"])

    # Simulate truncation cap on the 15 overflow OOD prompts (char cap = 4000 or 512 BGE tokens)
    scope_preds = read_jsonl(SCOPE_PREDS_PATH)
    overflow_rows = [r for r in scope_preds if r.get("outcome") == "context_overflow"]
    sim_caps = {}
    for cap_tokens in (512, 1024, 2048):
        still_over = 0
        for r in overflow_rows:
            total_tok = 0
            for cid in r["chunk_ids"]:
                t_len = bge_len_maps["legal_aware"][cid]
                total_tok += min(t_len, cap_tokens)
            # Add conservative ~400 tokens for prompt + question + 512 generation budget
            if total_tok + 400 + 512 >= 32768:
                still_over += 1
        sim_caps[str(cap_tokens)] = {"overflow_before": len(overflow_rows), "overflow_after": still_over}

    # In-sample BM25 threshold sweep (illustrative only)
    bm25_thresholds = {}
    for thr in np.quantile(bm25_out_s, [0.5, 0.7, 0.8, 0.9, 0.95]):
        t = round(float(thr), 2)
        rej_out = sum(s < t for s in bm25_out_s)
        rej_lab = sum(s < t for s in bm25_labor_s)
        bm25_thresholds[f"{t:.2f}"] = {
            "ood_rejected": rej_out,
            "ood_rejected_rate": round(rej_out / len(bm25_out_s), 4),
            "labor_false_rejected": rej_lab,
            "labor_false_rejected_rate": round(rej_lab / len(bm25_labor_s), 4),
        }

    e_ood = {
        "n_labor": len(labor_qs),
        "n_outside": len(outside_qs),
        "bm25_labor_scores": summarize_scores(bm25_labor_s),
        "bm25_outside_scores": summarize_scores(bm25_out_s),
        "bm25_roc_auc_in_sample": roc_auc_binary(bm25_labor_s, bm25_out_s),
        "bge_roc_auc_in_sample": bge_ood_auc,
        "bm25_thresholds_in_sample": bm25_thresholds,
        "giant_chunk_id": giant_id,
        "giant_chunk_chars": len(v1_by_id[giant_id]["content"]),
        "bm25_giant_in_top5_labor": giant_labor,
        "bm25_giant_in_top5_outside": giant_outside,
        "overflow_mitigation_simulation": sim_caps,
    }
    log(
        f"  OOD BM25 AUC={e_ood['bm25_roc_auc_in_sample']}, giant in top5: lab={giant_labor}, ood={giant_outside}; "
        f"sim_cap_512={sim_caps['512']}"
    )

    # =========================================================
    # E-TEST & E-LEAK: Dense CPU encodings (MiniLM & BGE-M3) + BM25 + RRF
    # =========================================================
    e_test: Dict[str, Any] = {}
    e_leak: Dict[str, Any] = {}
    if not args.skip_dense_test:
        hinted_dev_questions = [make_hinted_question(r, doc_names) for r in dev_v1]
        orig_dev_questions = [nfc(r.question) for r in dev_v1]
        test_questions = [nfc(r.question) for r in test_300]

        log("E-TEST & E-LEAK: Encoding queries with MiniLM (CPU, offline)...")
        all_qs = orig_dev_questions + hinted_dev_questions + test_questions
        mini_all_ranks, _ = dense_search_all(all_qs, MINILM_MODEL, MINILM_REV, MINILM_MAX_LEN, MINILM_PKL_PATH, v1_ids, FETCH_K)
        mini_dev_orig = {r.id: mini_all_ranks[i] for i, r in enumerate(dev_v1)}
        mini_dev_hint = {r.id: mini_all_ranks[len(dev_v1) + i] for i, r in enumerate(dev_v1)}
        mini_test = {r.id: mini_all_ranks[2 * len(dev_v1) + i] for i, r in enumerate(test_300)}

        log("E-TEST & E-LEAK: Encoding queries with BGE-M3 (CPU, offline — may take ~1-3 min)...")
        bge_all_ranks, _ = dense_search_all(all_qs, BGE_MODEL, BGE_REV, BGE_MAX_LEN, BGE_PKL_PATH, v1_ids, FETCH_K)
        bge_dev_orig = {r.id: bge_all_ranks[i] for i, r in enumerate(dev_v1)}
        bge_dev_hint = {r.id: bge_all_ranks[len(dev_v1) + i] for i, r in enumerate(dev_v1)}
        bge_test = {r.id: bge_all_ranks[2 * len(dev_v1) + i] for i, r in enumerate(test_300)}

        # BM25 on test and hinted dev (both content-only and content+metadata)
        log("E-TEST & E-LEAK: Running BM25 & Hybrid-RRF...")
        bm25_test = {r.id: [x[0] for x in bm25_v1_idx.search(nfc(r.question), FETCH_K)] for r in test_300}
        bm25_meta_test = {r.id: [x[0] for x in bm25_meta_idx.search(nfc(r.question), FETCH_K)] for r in test_300}
        rrf_test = {r.id: rrf_fuse(bm25_test[r.id], bge_test[r.id], RRF_K, 20) for r in test_300}
        rrf_meta_test = {r.id: rrf_fuse(bm25_meta_test[r.id], bge_test[r.id], RRF_K, 20) for r in test_300}

        # Evaluate E-TEST (article & clause)
        test_retrievers = {
            "minilm": mini_test,
            "bm25": bm25_test,
            "bm25_meta": bm25_meta_test,
            "bge_m3": bge_test,
            "rrf": rrf_test,
            "rrf_meta": rrf_meta_test,
        }
        e_test = {
            "note": "Hyperparameters locked from dev (k1=1.5, b=0.75, rrf_k=60, fetch_k=50). Test set has historical exposure and 300/300 questions mention explicit article numbers.",
            "article": {k: evaluate_from_rankings(test_300, rk, v1_by_id, "article", bge_len_maps["legal_aware"]) for k, rk in test_retrievers.items()},
            "clause": {k: evaluate_from_rankings(test_300, rk, v1_by_id, "clause", bge_len_maps["legal_aware"]) for k, rk in test_retrievers.items()},
            "mcnemar_test_hit5_article": {},
        }
        core4 = ("minilm", "bm25", "bge_m3", "rrf")
        pairs = [(core4[i], core4[j]) for i in range(len(core4)) for j in range(i + 1, len(core4))]
        for a, b in pairs:
            st = paired_hit_stats(
                e_test["article"][a]["hit_vectors"]["5"],
                e_test["article"][b]["hit_vectors"]["5"],
            )
            st["p_bonferroni_6"] = round(min(1.0, st["exact_mcnemar_p"] * 6), 8)
            e_test["mcnemar_test_hit5_article"][f"{a}_vs_{b}"] = st
        for k in ("minilm", "bm25", "bm25_meta", "bge_m3", "rrf", "rrf_meta"):
            m = e_test["article"][k]
            log(
                f"  TEST {k:9s} | H@1={m['hit_at_k']['1']['hits']}/300 H@5={m['hit_at_k']['5']['hits']}/300 "
                f"H@10={m['hit_at_k']['10']['hits']}/300 MRR@10={m['mrr_at_10']:.4f}"
            )

        # Evaluate E-LEAK (paired 95 dev Qs: no_hint vs with_hint)
        bm25_dev_hint = {r.id: [x[0] for x in bm25_v1_idx.search(hq, FETCH_K)] for r, hq in zip(dev_v1, hinted_dev_questions)}
        bm25_meta_dev_hint = {r.id: [x[0] for x in bm25_meta_idx.search(hq, FETCH_K)] for r, hq in zip(dev_v1, hinted_dev_questions)}
        rrf_dev_orig = {r.id: rrf_fuse(bm25_v1_rankings_content[r.id], bge_dev_orig[r.id], RRF_K, 20) for r in dev_v1}
        rrf_dev_hint = {r.id: rrf_fuse(bm25_dev_hint[r.id], bge_dev_hint[r.id], RRF_K, 20) for r in dev_v1}

        leak_systems = {
            "minilm": (mini_dev_orig, mini_dev_hint),
            "bm25": (bm25_v1_rankings_content, bm25_dev_hint),
            "bm25_meta": (ranks_meta_v1, bm25_meta_dev_hint),
            "bge_m3": (bge_dev_orig, bge_dev_hint),
            "rrf": (rrf_dev_orig, rrf_dev_hint),
        }
        e_leak = {
            "hint_template": "Theo Điều {article} của {document_name}, {question}",
            "n_pairs": len(dev_v1),
            "systems": {},
        }
        for name, (rk_no, rk_yes) in leak_systems.items():
            m_no = evaluate_from_rankings(dev_v1, rk_no, v1_by_id, "article", bge_len_maps["legal_aware"])
            m_yes = evaluate_from_rankings(dev_v1, rk_yes, v1_by_id, "article", bge_len_maps["legal_aware"])
            st1 = paired_hit_stats(m_no["hit_vectors"]["1"], m_yes["hit_vectors"]["1"])
            st5 = paired_hit_stats(m_no["hit_vectors"]["5"], m_yes["hit_vectors"]["5"])
            e_leak["systems"][name] = {
                "no_hint": m_no,
                "with_hint": m_yes,
                "paired_hit1": st1,
                "paired_hit5": st5,
                "delta_mrr_at_10": round(m_yes["mrr_at_10"] - m_no["mrr_at_10"], 4),
            }
            log(
                f"  LEAK {name:9s} | H@1 {m_no['hit_at_k']['1']['hits']}->{m_yes['hit_at_k']['1']['hits']} "
                f"| H@5 {m_no['hit_at_k']['5']['hits']}->{m_yes['hit_at_k']['5']['hits']} "
                f"| MRR@10 {m_no['mrr_at_10']:.4f}->{m_yes['mrr_at_10']:.4f}"
            )

        # Save dev + test rankings for Phase 2 Colab reuse (so BM25/Dense/RRF stay exact!)
        write_json(
            out_dir / "rankings_docx_v1.json",
            {
                "dev_v1_ids": [r.id for r in dev_v1],
                "test_ids": [r.id for r in test_300],
                "dev_bm25": bm25_v1_rankings_content,
                "dev_bm25_meta": ranks_meta_v1,
                "dev_minilm": mini_dev_orig,
                "dev_bge_m3": bge_dev_orig,
                "dev_rrf": rrf_dev_orig,
                "test_bm25": bm25_test,
                "test_minilm": mini_test,
                "test_bge_m3": bge_test,
                "test_rrf": rrf_test,
            },
        )
        # Verify reproduction against locked docx_full_9f23cb BGE-M3 test numbers
        locked_retr = json.loads(QWEN_DOCX_RETR_PATH.read_text(encoding="utf-8"))
        locked_test_bge = locked_retr["rankings"]["bge"][len(dev_v1) :]
        exact_top5_match = sum(
            bge_test[r.id][:5] == locked_test_bge[i][:5]
            for i, r in enumerate(test_300)
        )
        e_test["bge_repro_exact_top5_match_vs_docx_full_9f23cb"] = f"{exact_top5_match}/300"
        log(f"  Repro check vs docx_full_9f23cb BGE-M3 test top-5 exact match: {exact_top5_match}/300")

    # =========================================================
    # E-ERR: Export blinded 2-annotator human eval packet
    # =========================================================
    log("E-ERR: Exporting blinded 2-annotator human evaluation packets...")
    e_err = export_human_eval_packet(out_dir, v1_by_id)
    log(f"  Exported {e_err['round1_items']} round1/round2 items, {e_err['error_candidate_items']} error candidates.")

    # Save master config & metrics (strip hit_vectors into separate file to keep metrics.json readable)
    def strip_hv(obj: Any) -> Any:
        if isinstance(obj, dict):
            return {k: strip_hv(v) for k, v in obj.items() if k != "hit_vectors"}
        if isinstance(obj, list):
            return [strip_hv(x) for x in obj]
        return obj

    config = {
        "run_id": args.run_id,
        "git_commit": git_commit(),
        "seed": SEED,
        "device": "cpu",
        "k_values": list(K_VALUES),
        "rrf_k": RRF_K,
        "fetch_k": FETCH_K,
        "bm25": {"tokenizer": BM25_TOKENIZER, "version": pkg_version(BM25_TOKENIZER), "k1": 1.5, "b": 0.75, "unicode": "NFC"},
        "dense_models": {
            "minilm": {"model": MINILM_MODEL, "revision": MINILM_REV, "max_length": MINILM_MAX_LEN},
            "bge_m3": {"model": BGE_MODEL, "revision": BGE_REV, "max_length": BGE_MAX_LEN},
        },
        "packages": {
            p: pkg_version(p) for p in ("torch", "numpy", "transformers", "sentence-transformers")
        },
        "input_sha256": checksums,
        "chunk_pack_sha256": chunk_pack_hashes,
        "duration_seconds": round(time.time() - t0, 2),
    }
    metrics = {
        "run_id": args.run_id,
        "e_ch1_chunk_audit": e_ch1,
        "e_ch2_bm25_chunking": strip_hv(e_ch2),
        "e_meta_bm25_ablation": strip_hv(e_meta),
        "e_hier_v1_vs_v2": strip_hv(e_hier),
        "e_ood_scope": e_ood,
        "e_test_docx_4retrievers": strip_hv(e_test),
        "e_leak_article_hint": strip_hv(e_leak),
        "e_err_human_eval_packet": e_err,
    }
    write_json(out_dir / "config.json", config)
    write_json(out_dir / "metrics.json", metrics)
    (out_dir / "run.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    log(f"DONE. Saved to {out_dir}")


if __name__ == "__main__":
    main()
