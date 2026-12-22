"""Build a self-contained Colab T4 GPU experiment bundle for Phase 2 of the paper.

Packages exact SHA-256-locked inputs from the Phase 1 CPU run into a single ZIP and
writes a runnable Colab script + notebook supporting line-by-line Google Drive
checkpointing (so a session disconnect never loses completed predictions).

Phase 2 GPU experiments:
  - E-CH3: Dense embeddings (MiniLM-L12-v2 max_len=256 & BGE-M3 max_len=512) for
    all 6 new chunking baselines (fixed_300/500/800, paragraph, article, clause) +
    legal_aware content-only metadata ablation -> full 7 x 4 chunking matrix.
  - E-RERANK: Multilingual cross-encoder BAAI/bge-reranker-v2-m3 over top-50 of
    BGE-M3 and Hybrid-RRF (dev v1/v2 & test 300) + latency ms/query.
  - E-GEN: Qwen2.5-7B-Instruct NF4 + mDeBERTa NLI >= 0.80 (same locked prompt):
      * dev_no_rag (95 Qs, LLM-only baseline)
      * dev_bm25_rag (95 Qs)
      * dev_rrf_rag (95 Qs)
      * dev_rerank_rag (95 Qs)
      * test_bge_rag_recovery (300 Qs, recovers per-query ZIP lost in docx_full_9f23cb)
      * scope_bge_capped (50 labor + 50 OOD with 1024-token/chunk cap)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

COLAB_RUNNER_CODE = '''"""Self-contained Colab T4 runner for LegalRAG Phase 2 paper experiments.

Usage inside Colab (after mounting Google Drive and extracting bundle ZIP):
  python colab_gpu_runner.py --inputs /content/paper_gpu_inputs --out /content/drive/MyDrive/LegalRAG/paper_gpu_v1 --stage all
"""

from __future__ import annotations
import argparse, gc, gzip, hashlib, json, math, os, pickle, re, time, unicodedata
from collections import Counter
from pathlib import Path
from importlib.metadata import version as pkg_version

import numpy as np
import torch

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

MINILM_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MINILM_REV = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
BGE_MODEL = "BAAI/bge-m3"
BGE_REV = "5617a9f61b028005a4858fdac845db406aefb181"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
QWEN_MODEL = "Qwen/Qwen2.5-7B-Instruct"
QWEN_REV = "a09a35458c702b33eeacc393d103063234e8bc28"
NLI_MODEL = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
NLI_REV = "8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c"
RRF_K = 60
FETCH_K = 50
SEED = 42
NLI_THR = 0.80


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def read_jsonl(p: Path):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def read_jsonl_gz(p: Path):
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def save_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")


def norm_art(v):
    if v is None: return None
    s = str(v).strip()
    m = re.search(r"(\\d+)", s)
    return m.group(1) if m else s.lower()


def norm_cls(v):
    if v is None: return None
    s = str(v).strip()
    m = re.search(r"(\\d+)", s)
    return m.group(1) if m else s.lower()


def ref_matches_chunk(ref, chunk, level="article"):
    doc_id = chunk.get("document_id") or "unknown"
    if doc_id != ref["document_id"]:
        return False
    srefs = chunk.get("source_refs") or []
    ev = ref.get("evidence_chunk_ids")
    if ev:
        if chunk.get("chunk_id") in ev:
            return True
        return any((s.get("source_chunk_id") in ev) for s in srefs)
    if norm_art(chunk.get("article")) == norm_art(ref["article"]):
        if level != "clause" or ref.get("clause") is None:
            return True
        if norm_cls(chunk.get("clause")) == norm_cls(ref["clause"]):
            return True
    for s in srefs:
        if (s.get("document_id") or doc_id) == ref["document_id"] and norm_art(s.get("article")) == norm_art(ref["article"]):
            if level != "clause" or ref.get("clause") is None or norm_cls(s.get("clause")) == norm_cls(ref["clause"]):
                return True
    return False


def format_meta_text(c):
    parts = [str(c[k]) for k in ("chapter", "section", "article", "article_title") if c.get(k)]
    if c.get("clause"): parts.append(f"Khoản {c['clause']}")
    if c.get("point"): parts.append(f"Điểm {c['point']}")
    parts.append(c.get("content", ""))
    return nfc(" ".join(parts))


def encode_with_mean_pool(model, tokenizer, texts, max_len, batch_size):
    """Split oversized chunks into non-overlapping word/token windows, L2-norm mean pool."""
    # Fast path for chunks <= max_len
    lens = tokenizer(list(texts), truncation=False, return_length=True, verbose=False)["length"]
    short_idx = [i for i, l in enumerate(lens) if l <= max_len]
    long_idx = [i for i, l in enumerate(lens) if l > max_len]
    dim = model.get_sentence_embedding_dimension()
    out = np.zeros((len(texts), dim), dtype=np.float32)
    if short_idx:
        s_vecs = model.encode([texts[i] for i in short_idx], batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
        for pos, idx in enumerate(short_idx):
            out[idx] = s_vecs[pos]
    for idx in long_idx:
        words = texts[idx].split()
        # Approximate safe window of ~max_len*0.55 words for Vietnamese subwords
        win = max(64, int(max_len * 0.55))
        passages = [" ".join(words[j:j+win]) for j in range(0, max(1, len(words)), win)]
        p_vecs = model.encode(passages, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
        mean_v = p_vecs.mean(axis=0)
        nrm = np.linalg.norm(mean_v)
        out[idx] = mean_v / (nrm if nrm > 0 else 1.0)
    return out, len(long_idx)


def eval_rankings(qas, rankings, by_id, level="article", ks=(1, 3, 5, 10, 20)):
    n = len(qas)
    hits = {k: 0 for k in ks}
    mrr10 = 0.0
    for q in qas:
        ranked = [by_id[cid] for cid in rankings[q["id"]]]
        rels = [1 if any(ref_matches_chunk(r, c, level) for r in q["relevant"]) else 0 for c in ranked]
        first = next((i + 1 for i, r in enumerate(rels[:10]) if r), None)
        if first: mrr10 += 1.0 / first
        for k in ks:
            if any(rels[:k]): hits[k] += 1
    return {
        "n": n, "level": level,
        "hit_at_k": {str(k): {"hits": hits[k], "rate": round(hits[k]/n, 4)} for k in ks},
        "mrr_at_10": round(mrr10/n, 4),
    }


def rrf_fuse(ra, rb, k=RRF_K, top_n=50):
    sc = Counter()
    for rk in (ra, rb):
        for rank, cid in enumerate(rk, 1):
            sc[cid] += 1.0 / (k + rank)
    return [cid for cid, _ in sorted(sc.items(), key=lambda x: (-x[1], x[0]))[:top_n]]


def run_stage_chunk_dense(inp: Path, out: Path):
    from sentence_transformers import SentenceTransformer
    from transformers import AutoTokenizer
    print("=== STAGE E-CH3: Dense Chunking Matrix + Metadata Ablation ===", flush=True)
    dev_v1 = read_jsonl(inp / "dev_v1.jsonl")
    dev_v2 = read_jsonl(inp / "dev_v2.jsonl")
    test_300 = [q for q in read_jsonl(inp / "gold_qa.jsonl") if q.get("split") == "test"]
    strategies = ["legal_aware", "clause", "article", "paragraph", "fixed_300", "fixed_500", "fixed_800"]
    results = {}
    for mkey, mname, mrev, mlen, bsz in [
        ("minilm", MINILM_MODEL, MINILM_REV, 256, 64),
        ("bge_m3", BGE_MODEL, BGE_REV, 512, 16),
    ]:
        print(f"Loading {mkey}...", flush=True)
        tok = AutoTokenizer.from_pretrained(mname, revision=mrev)
        model = SentenceTransformer(mname, revision=mrev, device="cuda")
        model.max_seq_length = mlen
        q_dev = model.encode([nfc(q["question"]) for q in dev_v1], normalize_embeddings=True, batch_size=16, show_progress_bar=False)
        q_dev2 = model.encode([nfc(q["question"]) for q in dev_v2], normalize_embeddings=True, batch_size=16, show_progress_bar=False)
        q_test = model.encode([nfc(q["question"]) for q in test_300], normalize_embeddings=True, batch_size=16, show_progress_bar=False)

        variants = [(s, True) for s in strategies] + [("legal_aware_content_only", False)]
        for vname, use_meta in variants:
            sname = "legal_aware" if vname == "legal_aware_content_only" else vname
            chunks = read_jsonl_gz(inp / "chunks_pack" / f"{sname}.jsonl.gz")
            ids = [c["chunk_id"] for c in chunks]
            by_id = dict(zip(ids, chunks))
            texts = [format_meta_text(c) if use_meta else nfc(c.get("content", "")) for c in chunks]
            t0 = time.time()
            vecs, n_long = encode_with_mean_pool(model, tok, texts, mlen, bsz)
            enc_s = round(time.time() - t0, 2)
            def topk(qv, qlist):
                sims = qv @ vecs.T
                ord_ = np.argsort(-sims, axis=1, kind="stable")[:, :FETCH_K]
                return {q["id"]: [ids[i] for i in row] for q, row in zip(qlist, ord_)}
            rk1 = topk(q_dev, dev_v1)
            rk2 = topk(q_dev2, dev_v2)
            rkt = topk(q_test, test_300)
            results.setdefault(vname, {})[mkey] = {
                "encode_seconds": enc_s,
                "oversized_chunks_pooled": n_long,
                "dev_v1_article": eval_rankings(dev_v1, rk1, by_id, "article"),
                "dev_v1_clause": eval_rankings(dev_v1, rk1, by_id, "clause"),
                "dev_v2_article": eval_rankings(dev_v2, rk2, by_id, "article"),
                "dev_v2_clause": eval_rankings(dev_v2, rk2, by_id, "clause"),
                "test_article": eval_rankings(test_300, rkt, by_id, "article"),
                "test_clause": eval_rankings(test_300, rkt, by_id, "clause"),
            }
            print(f"  {mkey} {vname}: v1 H@5={results[vname][mkey]['dev_v1_article']['hit_at_k']['5']['hits']}/95, "
                  f"v2 H@5={results[vname][mkey]['dev_v2_article']['hit_at_k']['5']['hits']}/95 ({enc_s}s)", flush=True)
            save_json(out / "e_ch3_dense_chunking.json", results)
        del model, tok
        gc.collect(); torch.cuda.empty_cache()


def run_stage_rerank(inp: Path, out: Path):
    from sentence_transformers import CrossEncoder
    print("=== STAGE E-RERANK: BAAI/bge-reranker-v2-m3 ===", flush=True)
    ranks = json.loads((inp / "rankings_docx_v1.json").read_text(encoding="utf-8"))
    chunks = [c for c in read_jsonl(inp / "corpus_v1.jsonl") if c.get("retrieval_eligible", True)]
    by_id = {c["chunk_id"]: c for c in chunks}
    dev_v1 = read_jsonl(inp / "dev_v1.jsonl")
    dev_v2 = read_jsonl(inp / "dev_v2.jsonl")
    test_300 = [q for q in read_jsonl(inp / "gold_qa.jsonl") if q.get("split") == "test"]
    dev_v2_by_id = {q["id"]: q for q in dev_v2}

    ce = CrossEncoder(RERANK_MODEL, device="cuda", max_length=512)
    out_rerank = {"model": RERANK_MODEL, "pool_k": 50, "results": {}, "rankings": {}}
    for pool_name, qlist, pool_map in [
        ("dev_bge_rerank", dev_v1, ranks["dev_bge_m3"]),
        ("dev_rrf_rerank", dev_v1, ranks["dev_rrf"]),
        ("test_bge_rerank", test_300, ranks["test_bge_m3"]),
        ("test_rrf_rerank", test_300, ranks["test_rrf"]),
    ]:
        t0 = time.time()
        rk_out = {}
        for q in qlist:
            cids = pool_map[q["id"]][:50]
            pairs = [[nfc(q["question"]), format_meta_text(by_id[cid])] for cid in cids]
            scores = ce.predict(pairs, batch_size=32, show_progress_bar=False)
            order = np.argsort(-np.asarray(scores), kind="stable")
            rk_out[q["id"]] = [cids[int(i)] for i in order]
        dt = time.time() - t0
        out_rerank["rankings"][pool_name] = rk_out
        m = {
            "latency_ms_per_query": round(1000.0 * dt / len(qlist), 2),
            "article": eval_rankings(qlist, rk_out, by_id, "article"),
            "clause": eval_rankings(qlist, rk_out, by_id, "clause"),
        }
        if pool_name.startswith("dev_"):
            q2_subset = [dev_v2_by_id[q["id"]] for q in qlist]
            m["dev_v2_article"] = eval_rankings(q2_subset, rk_out, by_id, "article")
            m["dev_v2_clause"] = eval_rankings(q2_subset, rk_out, by_id, "clause")
        out_rerank["results"][pool_name] = m
        print(f"  {pool_name}: art H@5={m['article']['hit_at_k']['5']['hits']}/{len(qlist)} "
              f"MRR@10={m['article']['mrr_at_10']:.4f} ({m['latency_ms_per_query']} ms/Q)", flush=True)
    save_json(out / "e_rerank.json", out_rerank)
    del ce; gc.collect(); torch.cuda.empty_cache()


def run_stage_generation(inp: Path, out: Path):
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, pipeline
    print("=== STAGE E-GEN: Qwen2.5-7B NF4 + mDeBERTa NLI ===", flush=True)
    lock = json.loads((inp / "lock.json").read_text(encoding="utf-8"))
    prompt_sys = lock["prompt"]
    ranks = json.loads((inp / "rankings_docx_v1.json").read_text(encoding="utf-8"))
    rerank_path = out / "e_rerank.json"
    rerank_data = json.loads(rerank_path.read_text(encoding="utf-8"))["rankings"] if rerank_path.exists() else {}
    chunks = [c for c in read_jsonl(inp / "corpus_v1.jsonl") if c.get("retrieval_eligible", True)]
    by_id = {c["chunk_id"]: c for c in chunks}
    dev_v1 = read_jsonl(inp / "dev_v1.jsonl")
    test_300 = [q for q in read_jsonl(inp / "gold_qa.jsonl") if q.get("split") == "test"]
    scope_qs = json.loads((inp / "scope_questions.json").read_text(encoding="utf-8"))
    scope_bge_ranks = json.loads((inp / "scope_bge_top10.json").read_text(encoding="utf-8")) if (inp / "scope_bge_top10.json").exists() else None

    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    tok = AutoTokenizer.from_pretrained(QWEN_MODEL, revision=QWEN_REV)
    mdl = AutoModelForCausalLM.from_pretrained(QWEN_MODEL, revision=QWEN_REV, quantization_config=bnb, device_map="auto")
    nli_tok = AutoTokenizer.from_pretrained(NLI_MODEL, revision=NLI_REV)
    nli = pipeline("text-classification", model=NLI_MODEL, tokenizer=nli_tok, device=0, truncation=True, max_length=512)

    def norm_ws(s): return re.sub(r"\\s+", " ", nfc(s)).strip().casefold()

    def build_msgs(q_text, cids, cap_chars=None):
        if cids is None:
            return [{"role": "system", "content": "Bạn là trợ lý pháp luật lao động Việt Nam. Trả về đúng một đối tượng JSON với khóa claims là danh sách các nhận định ngắn trả lời câu hỏi, mỗi phần tử có khóa text. Tối đa ba nhận định."},
                    {"role": "user", "content": f"Câu hỏi: {q_text}"}]
        blocks = []
        for i, cid in enumerate(cids, 1):
            c = by_id[cid]
            content = c.get("content", "")
            if cap_chars and len(content) > cap_chars:
                content = content[:cap_chars]
            hdr = f"[S{i}] document_id={c.get('document_id')} | {c.get('article')} | Khoản {c.get('clause')} | Điểm {c.get('point')} | status={c.get('status','unknown')}"
            blocks.append(f"{hdr}\\n{content}")
        return [{"role": "system", "content": prompt_sys},
                {"role": "user", "content": "\\n\\n".join(blocks) + f"\\n\\nCâu hỏi: {q_text}"}]

    def verify(raw, cids):
        try:
            m = re.search(r"\\{.*\\}", raw, re.S)
            data = json.loads(m.group(0) if m else raw)
            claims = data["claims"]
            if not isinstance(claims, list): raise ValueError
        except Exception:
            return "invalid_json", []
        if not claims:
            return "abstained", []
        audited = []
        for cl in claims:
            if not isinstance(cl, dict) or not cl.get("text"):
                audited.append({"status": "invalid_claim"}); continue
            if cids is None:
                audited.append({"status": "no_rag_claim", "text": cl.get("text")}); continue
            src = str(cl.get("source", "")).strip()
            mm = re.fullmatch(r"S([1-5])", src)
            if not mm or int(mm.group(1)) > len(cids):
                audited.append({"status": "source_outside_context", "source": src}); continue
            c = by_id[cids[int(mm.group(1))-1]]
            if str(cl.get("document_id", "")).strip() != c.get("document_id"):
                audited.append({"status": "wrong_document", "cited_document_id": cl.get("document_id"), "actual_document_id": c.get("document_id")}); continue
            quote = str(cl.get("quote", "")).strip()
            if len(quote.split()) < 6 or norm_ws(quote) not in norm_ws(c.get("content", "")):
                audited.append({"status": "quote_unverified", "actual_document_id": c.get("document_id"), "chunk_id": c["chunk_id"]}); continue
            res = nli({"text": quote, "text_pair": str(cl["text"])})
            lab, sc = res["label"].lower(), float(res["score"])
            if "entail" in lab and sc >= NLI_THR:
                st = "automated_support"
            elif "contra" in lab and sc >= NLI_THR:
                st = "automated_contradiction"
            else:
                st = "needs_review"
            audited.append({"status": st, "chunk_id": c["chunk_id"], "actual_document_id": c.get("document_id"), "article": c.get("article"), "nli_label": lab, "nli_score": round(sc, 4), "text": cl["text"], "quote": quote})
        return "answered", audited

    arms = [
        ("dev_no_rag", dev_v1, None, None),
        ("dev_bm25_rag", dev_v1, ranks["dev_bm25"], None),
        ("dev_rrf_rag", dev_v1, ranks["dev_rrf"], None),
        ("test_bge_rag_recovery", test_300, ranks["test_bge_m3"], None),
    ]
    if "dev_rrf_rerank" in rerank_data:
        arms.append(("dev_rerank_rag", dev_v1, rerank_data["dev_rrf_rerank"], None))

    for arm_name, qlist, rk_map, cap_chars in arms:
        arm_dir = out / arm_name
        arm_dir.mkdir(parents=True, exist_ok=True)
        pred_file = arm_dir / "predictions.jsonl"
        done_ids = set()
        if pred_file.exists():
            done_ids = {r["query_id"] for r in read_jsonl(pred_file)}
        print(f"  Running {arm_name}: {len(done_ids)}/{len(qlist)} already checkpointed", flush=True)
        with pred_file.open("a", encoding="utf-8") as pf:
            for q in qlist:
                qid = q["id"]
                if qid in done_ids:
                    continue
                cids = rk_map[qid][:5] if rk_map else None
                msgs = build_msgs(q["question"], cids, cap_chars=cap_chars)
                text_in = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
                enc = tok(text_in, return_tensors="pt")
                if enc["input_ids"].shape[1] + 512 >= 32768:
                    rec = {"query_id": qid, "outcome": "context_overflow", "chunk_ids": cids, "claims": [], "input_tokens": int(enc["input_ids"].shape[1])}
                else:
                    enc = {k: v.to(mdl.device) for k, v in enc.items()}
                    with torch.no_grad():
                        gen = mdl.generate(**enc, max_new_tokens=512, do_sample=False)
                    raw = tok.decode(gen[0][enc["input_ids"].shape[1]:], skip_special_tokens=True)
                    outcome, audited = verify(raw, cids)
                    rec = {"query_id": qid, "outcome": outcome, "chunk_ids": cids, "raw_output": raw, "claims": audited, "input_tokens": int(enc["input_ids"].shape[1])}
                pf.write(json.dumps(rec, ensure_ascii=False) + "\\n")
                pf.flush()
        # Summarize completed arm
        all_rows = read_jsonl(pred_file)
        outcomes = Counter(r["outcome"] for r in all_rows)
        cstatus = Counter(c["status"] for r in all_rows for c in r.get("claims", []))
        sup_q = sum(any(c.get("status") == "automated_support" for c in r.get("claims", [])) for r in all_rows)
        save_json(arm_dir / "metrics.json", {"arm": arm_name, "n": len(all_rows), "outcomes": dict(outcomes), "claim_status": dict(cstatus), "questions_with_automated_support": sup_q})
        print(f"  DONE {arm_name}: n={len(all_rows)} outcomes={dict(outcomes)} supported_Q={sup_q}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stage", choices=["all", "chunk_dense", "rerank", "generation"], default="all")
    args = p.parse_args()
    assert torch.cuda.is_available(), "CUDA GPU required (e.g., Colab T4)"
    lock = json.loads((args.inputs / "lock.json").read_text(encoding="utf-8"))
    for arc, expected_sha in lock.get("files_sha256", {}).items():
        actual_sha = sha256_file(args.inputs / arc)
        assert actual_sha == expected_sha, f"SHA-256 mismatch for {arc}: {actual_sha} != {expected_sha}"
    print(f"Verified {len(lock.get('files_sha256', {}))} input SHA-256 checksums.", flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(SEED); np.random.seed(SEED)
    save_json(args.out / "env.json", {
        "gpu": torch.cuda.get_device_name(0),
        "packages": {k: pkg_version(k) for k in ("torch", "transformers", "sentence-transformers", "bitsandbytes", "accelerate")},
    })
    if args.stage in ("all", "chunk_dense"):
        run_stage_chunk_dense(args.inputs, args.out)
    if args.stage in ("all", "rerank"):
        run_stage_rerank(args.inputs, args.out)
    if args.stage in ("all", "generation"):
        run_stage_generation(args.inputs, args.out)
    print("ALL_REQUESTED_STAGES_DONE", flush=True)


if __name__ == "__main__":
    main()
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-run-id", default="paper_cpu_20261222_v1")
    parser.add_argument("--out-zip", type=Path, default=REPO_ROOT / "output/paper_experiments/paper_gpu_bundle_v1.zip")
    parser.add_argument("--out-nb", type=Path, default=REPO_ROOT / "notebooks/colab_paper_experiments.ipynb")
    args = parser.parse_args()

    cpu_dir = REPO_ROOT / "output/paper_experiments" / args.cpu_run_id
    lock_src = json.loads((REPO_ROOT / "output/diagnostics/docx_full_9f23cb/lock.json").read_text(encoding="utf-8"))
    lock_payload = {
        "cpu_run_id": args.cpu_run_id,
        "prompt": lock_src["generation"]["prompt"],
        "prompt_sha256": lock_src["prompt_sha256"],
        "generator": lock_src["generation"]["generator"],
        "generator_revision": lock_src["generation"]["generator_revision"],
        "verifier": lock_src["generation"]["verifier"],
        "nli_revision": lock_src["generation"]["nli_revision"],
        "semantic_threshold": lock_src["generation"]["semantic_threshold"],
        "seed": 42,
    }

    files_to_pack = {
        "corpus_v1.jsonl": REPO_ROOT / "data/chunks/docx_legal_v1/all_legal_aware.jsonl",
        "dev_v1.jsonl": REPO_ROOT / "data/qa/dev_no_article_numbers_20261203.jsonl",
        "dev_v2.jsonl": REPO_ROOT / "data/qa/dev_docx_v2_20261208.jsonl",
        "gold_qa.jsonl": REPO_ROOT / "data/qa/gold_retrieval.jsonl",
        "scope_questions.json": REPO_ROOT / "output/retrieval/bge_docx_scope_ae1d0446/questions.json",
        "rankings_docx_v1.json": cpu_dir / "rankings_docx_v1.json",
    }
    for s in ("legal_aware", "clause", "article", "paragraph", "fixed_300", "fixed_500", "fixed_800"):
        files_to_pack[f"chunks_pack/{s}.jsonl.gz"] = cpu_dir / "chunks_pack" / f"{s}.jsonl.gz"

    missing = [f"{k} -> {v}" for k, v in files_to_pack.items() if not v.exists()]
    if missing:
        raise FileNotFoundError(f"Missing inputs (finish Phase 1 CPU run first):\n" + "\n".join(missing))

    args.out_zip.parent.mkdir(parents=True, exist_ok=True)
    hashes = {}
    with zipfile.ZipFile(args.out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for arc, src in files_to_pack.items():
            raw = src.read_bytes()
            hashes[arc] = hashlib.sha256(raw).hexdigest()
            z.writestr(arc, raw)
        lock_payload["files_sha256"] = hashes
        z.writestr("lock.json", json.dumps(lock_payload, ensure_ascii=False, indent=2) + "\n")
        z.writestr("colab_gpu_runner.py", COLAB_RUNNER_CODE)

    # Also emit Colab notebook pointing to Drive checkpoint directory
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "accelerator": "GPU",
        },
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# LegalRAG Paper — Phase 2 GPU Experiments (Colab T4)\n",
                    "\n",
                    "Runs E-CH3 (7x2 dense chunking matrix + content-only metadata ablation), ",
                    "E-RERANK (`BAAI/bge-reranker-v2-m3`), and E-GEN (`Qwen2.5-7B-Instruct` NF4: ",
                    "no-RAG, BM25-RAG, Hybrid-RRF-RAG, Rerank-RAG, and test 300-Q recovery) with ",
                    "line-by-line Google Drive checkpointing.\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "from google.colab import drive\n",
                    "drive.mount('/content/drive')\n",
                    "!pip install -q sentence-transformers transformers accelerate bitsandbytes sentencepiece\n",
                    "!nvidia-smi\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import zipfile, pathlib\n",
                    "ZIP_PATH = '/content/drive/MyDrive/LegalRAG/paper_gpu_bundle_v1.zip'  # upload here\n",
                    "INP = pathlib.Path('/content/paper_gpu_inputs')\n",
                    "INP.mkdir(parents=True, exist_ok=True)\n",
                    "with zipfile.ZipFile(ZIP_PATH) as z:\n",
                    "    z.extractall(INP)\n",
                    "print('Extracted:', sorted(p.name for p in INP.iterdir()))\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "OUT = '/content/drive/MyDrive/LegalRAG/paper_gpu_results_v1'\n",
                    "!python /content/paper_gpu_inputs/colab_gpu_runner.py --inputs /content/paper_gpu_inputs --out {OUT} --stage all\n",
                    "!zip -r /content/drive/MyDrive/LegalRAG/paper_gpu_results_v1.zip {OUT}\n",
                ],
            },
        ],
    }
    args.out_nb.parent.mkdir(parents=True, exist_ok=True)
    args.out_nb.write_text(json.dumps(nb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Bundle ZIP: {args.out_zip} ({args.out_zip.stat().st_size / 1e6:.2f} MB)")
    print(f"Notebook:   {args.out_nb}")


if __name__ == "__main__":
    main()
