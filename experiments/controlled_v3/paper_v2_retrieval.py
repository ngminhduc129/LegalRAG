"""Controlled LegalRAG paper retrieval experiments. No legacy ranking is reused.

The frozen queries and packed chunk strategies are inputs, not regenerated data.
The primary matrix evaluates the ORIGINAL test text, all metadata conditions,
and the same strict gold matcher. Hint variants only modify query text.
"""
from __future__ import annotations

import gc
import gzip
import hashlib
import json
import math
import os
import time
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from paper_v2_metrics import audit_variants, evaluate, holm, make_variants, paired, strict_match

STRATEGIES = ("legal_aware", "clause", "article", "paragraph", "fixed_300", "fixed_500", "fixed_800")
MODELS = {
    "minilm": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "e8f8c211226b894fcb81acc59f3b34ba3efd5f42", 256, 64),
    "bge_m3": ("BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181", 512, 16),
}
CONTEXT_MODEL = "Qwen/Qwen2.5-7B-Instruct"
CONTEXT_REV = "a09a35458c702b33eeacc393d103063234e8bc28"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
BM25_TOKENIZER_VERSION = "9.5.0"
POOL_SIZES = (20, 50, 100)
FETCH = 100
RRF_K = 60
BUDGET = 2048
SEED = 42


def nfc(text):
    return unicodedata.normalize("NFC", str(text or ""))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_rows(path):
    path = Path(path)
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_json(path, value):
    """Atomic checkpoint: a failed write never invalidates a completed file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=None)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def runtime_fingerprint(torch):
    import platform
    from importlib.metadata import version
    return {
        "python": platform.python_version(),
        "packages": {name: version(name) for name in ("numpy", "torch", "transformers", "sentence-transformers", "underthesea", "huggingface-hub")},
        "gpu": torch.cuda.get_device_name(0),
        "gpu_capability": list(torch.cuda.get_device_capability(0)) if hasattr(torch.cuda, "get_device_capability") else None,
        "cuda_build": getattr(getattr(torch, "version", None), "cuda", None),
    }


def stage_manifest(out, name, config):
    p = out / (name + "_manifest.json")
    if p.exists():
        if read_json(p) != config:
            raise ValueError(f"Experiment configuration changed: {p}; use a new output directory")
    else:
        write_json(p, config)


def load_test(inp, smoke=False):
    rows = [r for r in read_rows(inp / "gold_qa.jsonl") if r.get("split") == "test"]
    if len(rows) != 300 or len({r["id"] for r in rows}) != 300:
        raise ValueError("Expected 300 distinct frozen test IDs")
    return rows[:3] if smoke else rows


def by_chunk_id(chunks):
    by_id = {c["chunk_id"]: c for c in chunks}
    if len(by_id) != len(chunks):
        raise ValueError("Duplicate chunk IDs")
    return by_id


def canonical_corpus(inp):
    return [c for c in read_rows(inp / "corpus_v1.jsonl") if c.get("retrieval_eligible", True)]


def chunks_for(inp, strategy, canonical):
    rows = read_rows(inp / "chunks_pack" / (strategy + ".jsonl.gz"))
    by_id = by_chunk_id(rows)
    if strategy == "legal_aware":
        orig = by_chunk_id(canonical)
        if set(orig) != set(by_id):
            raise ValueError("Canonical corpus and legal-aware pack disagree on IDs")
        for cid, c in by_id.items():
            keys = ("document_id", "chapter", "section", "article", "article_title", "clause", "point", "content")
            if any(c.get(k) != orig[cid].get(k) for k in keys):
                raise ValueError(f"Canonical chunk fields differ for {cid}")
        # Generation uses the exact corpus_v1 content, not a differently derived chunk.
        return canonical
    return rows


def smoke_chunks(chunks, qas):
    """Small structural smoke cohort, not a benchmark or tuning sample.

    Fixed lexically ordered 120 chunks plus all gold-matching chunks for the
    three smoke queries; all IDs are genuine corpus IDs. Gold is used only
    for this explicitly labeled smoke fixture, never for full retrieval.
    """
    ordered = sorted(chunks, key=lambda c: c["chunk_id"])
    selected = {c["chunk_id"] for c in ordered[:120]}
    selected.update(c["chunk_id"] for c in ordered
                    if any(strict_match(r,c) for q in qas for r in q["relevant"]))
    result = [c for c in chunks if c["chunk_id"] in selected]
    if len(result)<FETCH:
        raise ValueError("Smoke corpus has too few candidates")
    return result


def format_passage(chunk, metadata):
    if not metadata:
        return nfc(chunk.get("content", ""))
    # Fixed prefix template across both lexical and dense retrievers; no gold labels.
    p = [str(chunk[k]) for k in ("document_name", "document_number", "chapter", "section", "article", "article_title") if chunk.get(k)]
    if chunk.get("clause"):
        p.append(f"Khoản {chunk['clause']}")
    if chunk.get("point"):
        p.append(f"Điểm {chunk['point']}")
    p.append(chunk.get("content", ""))
    return nfc(" ".join(p))


class BM25:
    """Same positive-IDF BM25 formula as the repo; zero-score fill is explicit."""
    def __init__(self, ids, texts, tokenize, k1=1.5, b=0.75):
        self.ids, self.tokenize, self.k1, self.b = list(ids), tokenize, k1, b
        self.postings = defaultdict(dict)
        self.lengths = []
        for i, text in enumerate(texts):
            tokens = tokenize(text)
            self.lengths.append(len(tokens))
            for term, tf in Counter(tokens).items():
                self.postings[term][i] = tf
        avgdl = sum(self.lengths) / max(1, len(self.lengths))
        self.norms = [k1 * (1 - b + b * dl / max(avgdl, 1e-12)) for dl in self.lengths]
        self.zero_order = sorted(range(len(ids)), key=lambda i: self.ids[i])

    def rank(self, query, k):
        if k > len(self.ids):
            raise ValueError("Pool bigger than corpus")
        scores = defaultdict(float)
        for term, qtf in Counter(self.tokenize(query)).items():
            post = self.postings.get(term, {})
            if not post:
                continue
            df = len(post)
            idf = math.log((len(self.ids) - df + 0.5) / (df + 0.5) + 1.0)
            for i, tf in post.items():
                scores[i] += qtf * idf * tf * (self.k1 + 1) / (tf + self.norms[i])
        ordered = sorted(scores, key=lambda i: (-scores[i], self.ids[i]))[:k]
        positive = len(ordered)
        if positive < k:
            seen = set(ordered)
            ordered.extend(i for i in self.zero_order if i not in seen and len(ordered) < k)
        return [self.ids[i] for i in ordered], k - positive


def token_length(tok, text, special=False):
    return len(tok.encode(text, add_special_tokens=special, truncation=False))


def safe_windows(tok, text, max_len):
    """Return contiguous exact substrings, each verified after tokenizing.

    Fast tokenizer offsets guide cuts in the ORIGINAL text instead of decoding
    token IDs. If a substring expands on retokenization, recursively bisect.
    No text is silently clipped and no approximate words/token assumption is used.
    """
    original_tokens = token_length(tok, text, special=True)
    if original_tokens <= max_len:
        return [text], original_tokens
    cap = max_len - int(tok.num_special_tokens_to_add(pair=False))
    if cap < 1:
        raise ValueError("No model tokens available")
    cuts = [0]
    try:
        encoded = tok(text, add_special_tokens=False, truncation=False, return_offsets_mapping=True)
        offsets = encoded["offset_mapping"]
        for i in range(cap, len(offsets), cap):
            pos = int(offsets[i][0])
            if cuts[-1] < pos < len(text):
                cuts.append(pos)
    except (TypeError, NotImplementedError, KeyError, AttributeError):
        # Slow tokenizers still use exact re-tokenization and original text.
        pass
    cuts.append(len(text))
    windows = []

    def admit(piece):
        if token_length(tok, piece, special=True) <= max_len:
            windows.append(piece)
        elif len(piece) > 1:
            cut = len(piece) // 2
            admit(piece[:cut])
            admit(piece[cut:])
        else:
            raise ValueError("Single-character input exceeds model context")

    for a, b in zip(cuts, cuts[1:]):
        admit(text[a:b])
    if "".join(windows) != text:
        raise AssertionError("Windowing lost original text")
    return windows, original_tokens


def summarize_lengths(vals):
    import numpy as np
    a = np.asarray(vals, dtype=np.float64)
    return {"n": len(vals), "mean": float(a.mean()), "p50": float(np.quantile(a, .5)),
            "p95": float(np.quantile(a, .95)), "max": float(a.max())} if len(vals) else {"n": 0}


def encode_windows(model, texts, limit, batch_size):
    """Mean normalized window embeddings then L2 normalize per input."""
    import numpy as np
    tok = model.tokenizer
    pieces, owners, lengths, n_windows = [], [], [], []
    for i, text in enumerate(texts):
        ws, length = safe_windows(tok, text, limit)
        pieces.extend(ws)
        owners.extend([i] * len(ws))
        lengths.append(length)
        n_windows.append(len(ws))
    arr = np.zeros((len(texts), model.get_sentence_embedding_dimension()), dtype=np.float32)
    # Bounded accumulation avoids materializing every window embedding at once.
    for start in range(0, len(pieces), batch_size * 8):
        stop = start + batch_size * 8
        vecs = model.encode(pieces[start:stop], batch_size=batch_size,
                            normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
        np.add.at(arr, owners[start:stop], np.asarray(vecs, dtype=np.float32))
    arr /= np.asarray(n_windows, dtype=np.float32)[:, None]
    arr /= np.maximum(np.linalg.norm(arr, axis=1, keepdims=True), 1e-12)
    audit = {"tokens_before_windowing": summarize_lengths(lengths),
             "oversize_inputs": sum(n > limit for n in lengths),
             "oversize_rate": sum(n > limit for n in lengths) / max(1, len(lengths)),
             "windows_encoded": sum(n_windows), "window_count": summarize_lengths(n_windows),
             "max_input_tokens": limit, "silently_truncated_inputs": 0,
             "policy": "contiguous original-text substrings, exact retokenization; equal mean of L2-normalized windows"}
    return arr, audit


def rank_dense(query_vectors, doc_vectors, ids, qlist, k=FETCH):
    import numpy as np
    sims = query_vectors @ doc_vectors.T
    # Stable ordering independent of input chunk order, including ties.
    cid_order = np.argsort(np.asarray(ids), kind="stable")
    first = np.argsort(-sims[:, cid_order], axis=1, kind="stable")[:, :k]
    return {q["id"]: [ids[int(cid_order[i])] for i in row] for q, row in zip(qlist, first)}


def rrf_fuse(a, b, top_n=FETCH):
    if min(len(a), len(b)) < top_n:
        raise ValueError("RRF inputs are shallower than requested output")
    if len(set(a)) != len(a) or len(set(b)) != len(b):
        raise ValueError("Duplicate candidate IDs")
    scores = defaultdict(float)
    for ranking in (a, b):
        for rank, cid in enumerate(ranking, 1):
            scores[cid] += 1 / (RRF_K + rank)
    return sorted(scores, key=lambda cid: (-scores[cid], cid))[:top_n]


def context_block(chunk):
    return nfc(f"document_id={chunk.get('document_id')} | {chunk.get('article')} | "
               f"Khoản {chunk.get('clause')} | Điểm {chunk.get('point')} | status={chunk.get('status', 'unknown')}\n"
               + chunk.get("content", ""))


class ContextBudget:
    """Qwen-token context-only budget, whole chunks, deterministic rank order.

    Independent token lengths are used for conservative preselection. Final
    concatenated text is always re-tokenized, dropping final selected chunks
    if boundary effects exceed the cap. No partial chunk gets gold credit.
    """
    def __init__(self, chunks, tokenizer, budget=BUDGET):
        self.tok, self.budget = tokenizer, budget
        self.blocks = {c["chunk_id"]: context_block(c) for c in chunks}
        self.cost = {cid: token_length(tokenizer, "\n\n"+v) for cid, v in self.blocks.items()}
        self.actual_tokens = lru_cache(maxsize=25000)(self._actual_tokens)
        self.admit = lru_cache(maxsize=25000)(self._admit)

    def _actual_tokens(self, ids):
        return token_length(self.tok, "\n\n".join(self.blocks[cid] for cid in ids)) if ids else 0

    def _admit(self, ids):
        selected, total = [], 0
        for cid in ids:
            cost = self.cost[cid]
            if total + cost <= self.budget:
                selected.append(cid)
                total += cost
        actual = self.actual_tokens(tuple(selected))
        while actual > self.budget:
            selected.pop()
            actual = self.actual_tokens(tuple(selected))
        return tuple(selected), actual


def validate_rankings(qs, ranks, by_id, depth=FETCH):
    if set(ranks) != {q["id"] for q in qs}:
        raise ValueError("Ranking IDs and query IDs differ")
    for qid, r in ranks.items():
        if len(r) != depth or len(set(r)) != len(r) or any(cid not in by_id for cid in r):
            raise ValueError(f"Invalid candidate pool for {qid}: expected {depth} unique corpus IDs")


def score_condition(qs, rankings, by_id, budgeter):
    validate_rankings(qs, rankings, by_id)
    top5 = evaluate(qs, rankings, by_id)
    budget_ranks, lengths, top5_lengths = {}, [], []
    for q in qs:
        qid = q["id"]
        r = rankings[qid]
        selected, tokens = budgeter.admit(tuple(r))
        budget_ranks[qid] = list(selected)
        lengths.append({"query_id": qid, "budget_tokens": tokens, "budget_chunks": len(selected)})
        top5_lengths.append(budgeter.actual_tokens(tuple(r[:5])))
    budget = evaluate(qs, budget_ranks, by_id)
    return {"top_k": top5, "budget": budget,
            "budget_definition": {"tokenizer": CONTEXT_MODEL, "revision": CONTEXT_REV,
                                  "context_only_tokens": budgeter.budget, "rank_scan_depth": FETCH,
                                  "admission": "highest-ranked whole chunks fitting cap; no partial chunks"},
            "budget_rankings": budget_ranks, "budget_per_query": lengths,
            "budget_tokens": summarize_lengths([x["budget_tokens"] for x in lengths]),
            "budget_chunks": summarize_lengths([x["budget_chunks"] for x in lengths]),
            "top5_context_tokens": summarize_lengths(top5_lengths),
            "top5_over_budget_rate": sum(x > budgeter.budget for x in top5_lengths) / len(qs)}


def _matrix_path(out, strategy, metadata, arm):
    return out / "retrieval_conditions" / f"{strategy}__meta{int(metadata)}__{arm}.json"


def _variants_for(strategy, original, variants):
    return {"original": original, **variants} if strategy == "legal_aware" else {"original": original}


def _write_condition(path, arm, strategy, metadata, query_groups, rank_groups, by_id, budgeter, telemetry, config_hash):
    results = {name: score_condition(qs, rank_groups[name], by_id, budgeter)
               for name, qs in query_groups.items()}
    write_json(path, {"manifest_sha256":config_hash, "arm": arm, "strategy": strategy, "metadata": metadata,
                     "telemetry": telemetry, "rankings": rank_groups, "scores": results})


def verify_condition(path, arm, strategy, metadata, config_hash, groups, by_id):
    obj=read_json(path)
    if (obj["arm"],obj["strategy"],obj["metadata"],obj["manifest_sha256"]) != (arm,strategy,metadata,config_hash):
        raise ValueError(f"Stage checkpoint configuration mismatch: {path}")
    if set(obj["rankings"]) != set(groups) or set(obj["scores"]) != set(groups):
        raise ValueError(f"Stage checkpoint query groups mismatch: {path}")
    for g,qs in groups.items():
        validate_rankings(qs,obj["rankings"][g],by_id)
        if [row["query_id"] for row in obj["scores"][g]["top_k"]["rows"]] != [q["id"] for q in qs]:
            raise ValueError(f"Stage checkpoint metric IDs mismatch: {path}")
    return obj


def run_retrieval(inp: Path, out: Path, *, smoke=False):
    import numpy as np
    import torch
    from importlib.metadata import version
    from underthesea import word_tokenize
    from sentence_transformers import SentenceTransformer
    from transformers import AutoTokenizer

    inp, out = Path(inp), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    qas = load_test(inp, smoke)
    canon = canonical_corpus(inp)
    strategies = ("legal_aware",) if smoke else STRATEGIES
    metadata_options = (True,) if smoke else (False,True)
    variants = make_variants(qas, canon)
    if set(variants) != {"no_hint", "article_only", "instrument_only", "both"}:
        raise ValueError("Missing controlled hint variants")
    for variant, qs in variants.items():
        if [q["id"] for q in qs] != [q["id"] for q in qas]:
            raise ValueError(f"Hint variant {variant} changed frozen query IDs/order")
        if [q["relevant"] for q in qs] != [q["relevant"] for q in qas]:
            raise ValueError(f"Hint variant {variant} changed gold labels")
    if version("underthesea") != BM25_TOKENIZER_VERSION:
        raise RuntimeError(f"Install pinned underthesea=={BM25_TOKENIZER_VERSION}")
    config = {"version": "controlled-v1", "smoke": smoke, "seed": SEED,
              "input_lock_sha256": sha(inp/"lock.json"), "implementation_sha256": sha(__file__),
              "runtime": runtime_fingerprint(torch), "metrics_sha256":sha(Path(__file__).with_name("paper_v2_metrics.py")),
              "query_ids": [q["id"] for q in qas],
              "strategies": list(strategies), "metadata": list(metadata_options),
              "smoke_corpus_policy": "120 lexically ordered canonical chunks + matching gold chunks (smoke only; not a benchmark)" if smoke else None,
              "metadata_fields": ["document_name", "document_number", "chapter", "section", "article", "article_title", "clause", "point"],
              "query_groups": ["original", *variants.keys()], "hint_scope": "legal_aware only, fixed test QIDs; not held-out",
              "models": {k: list(v) for k, v in MODELS.items()},
              "bm25": {"tokenizer": "underthesea", "version": version("underthesea"), "k1": 1.5, "b": .75, "unicode": "NFC"},
              "rrf": {"k": RRF_K, "input_depth_each": FETCH, "output_depth": FETCH},
              "context_budget": BUDGET, "context_tokenizer": [CONTEXT_MODEL, CONTEXT_REV]}
    stage_manifest(out, "retrieval", config)
    config_hash=sha(out/"retrieval_manifest.json")
    write_json(out/"hint_variants.json", variants)
    write_json(out/"hint_audit.json", audit_variants(variants))
    qwen_tok = AutoTokenizer.from_pretrained(CONTEXT_MODEL, revision=CONTEXT_REV)
    np.random.seed(SEED)
    torch.manual_seed(SEED)

    @lru_cache(maxsize=8192)
    def query_tokenize(txt):
        return tuple(word_tokenize(nfc(txt).lower().strip(), format="text").split())
    def tokenize(txt):
        return tuple(word_tokenize(nfc(txt).lower().strip(), format="text").split())
    
    for strategy in strategies:
        chunks = chunks_for(inp, strategy, canon)
        if smoke:
            chunks = smoke_chunks(chunks,qas)
        by_id = by_chunk_id(chunks)
        ids = list(by_id)
        if len(ids) < FETCH:
            raise ValueError("Corpus has insufficient candidates")
        groups = _variants_for(strategy, qas, variants)
        paths = [_matrix_path(out,strategy,meta,"bm25") for meta in metadata_options]
        if all(p.exists() for p in paths):
            continue
        budgeter = ContextBudget(chunks, qwen_tok)
        for meta, path in zip(metadata_options,paths):
            if path.exists():
                continue
            print(f"[BM25] {strategy} metadata={meta}", flush=True)
            texts = [format_passage(c,meta) for c in chunks]
            t0 = time.perf_counter()
            index = BM25(ids, texts, tokenize)
            index.tokenize = query_tokenize
            index_seconds = time.perf_counter()-t0
            rankings, fallback, elapsed = {}, {}, {}
            for name, qs in groups.items():
                t0 = time.perf_counter()
                ranks = {q["id"]: index.rank(q["question"], FETCH) for q in qs}
                elapsed[name] = time.perf_counter()-t0
                rankings[name] = {qid: v[0] for qid,v in ranks.items()}
                fallback[name] = {qid: v[1] for qid,v in ranks.items()}
            telemetry = {"index_seconds": index_seconds, "retrieve_seconds": elapsed,
                         "lexical_token_length": summarize_lengths(index.lengths),
                         "zero_score_fill_per_query": fallback}
            _write_condition(path,"bm25",strategy,meta,groups,rankings,by_id,budgeter,telemetry,config_hash)
    
    for name,(model_name,revision,limit,batch) in MODELS.items():
        work = [(s,m) for s in strategies for m in metadata_options
                if not _matrix_path(out,s,m,name).exists()]
        if not work:
            continue
        model = SentenceTransformer(model_name, revision=revision, device="cuda")
        model.max_seq_length = limit
        all_groups = {"original":qas, **variants}
        vectors, query_audits = {}, {}
        for group,qs in all_groups.items():
            vectors[group], query_audits[group] = encode_windows(model,[nfc(q["question"]) for q in qs],limit,batch)
        for strategy in strategies:
            if not any(s==strategy for s,_ in work):
                continue
            chunks = chunks_for(inp,strategy,canon)
            if smoke:
                chunks = smoke_chunks(chunks,qas)
            by_id = by_chunk_id(chunks)
            ids = list(by_id)
            budgeter = ContextBudget(chunks,qwen_tok)
            groups = _variants_for(strategy,qas,variants)
            for meta in metadata_options:
                path = _matrix_path(out,strategy,meta,name)
                if path.exists():
                    continue
                print(f"[{name}] {strategy} metadata={meta}", flush=True)
                texts = [format_passage(c,meta) for c in chunks]
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                doc_vectors,audit = encode_windows(model,texts,limit,batch)
                torch.cuda.synchronize()
                telemetry = {"encode_seconds":time.perf_counter()-t0,"documents":audit,
                             "queries":{g:query_audits[g] for g in groups}}
                rankings = {g:rank_dense(vectors[g],doc_vectors,ids,qs) for g,qs in groups.items()}
                _write_condition(path,name,strategy,meta,groups,rankings,by_id,budgeter,telemetry,config_hash)
                del doc_vectors
            del budgeter
        del model
        gc.collect()
        torch.cuda.empty_cache()
    
    for strategy in strategies:
        chunks = chunks_for(inp,strategy,canon)
        if smoke:
            chunks = smoke_chunks(chunks,qas)
        by_id = by_chunk_id(chunks)
        groups = _variants_for(strategy,qas,variants)
        budgeter = None
        for meta in metadata_options:
            path = _matrix_path(out,strategy,meta,"rrf")
            if path.exists():
                continue
            if budgeter is None:
                budgeter = ContextBudget(chunks,qwen_tok)
            a = verify_condition(_matrix_path(out,strategy,meta,"bm25"),"bm25",strategy,meta,config_hash,groups,by_id)["rankings"]
            b = verify_condition(_matrix_path(out,strategy,meta,"bge_m3"),"bge_m3",strategy,meta,config_hash,groups,by_id)["rankings"]
            ranks = {g:{q["id"]:rrf_fuse(a[g][q["id"]],b[g][q["id"]]) for q in qs}
                     for g,qs in groups.items()}
            _write_condition(path,"rrf",strategy,meta,groups,ranks,by_id,budgeter,
                             {"input_depth_each":FETCH,"rrf_k":RRF_K},config_hash)
    # Summaries retain exact per-query rankings in their separate condition files.
    matrix, hint_stats, generation = {}, {}, {}
    for strategy in strategies:
        chunks=chunks_for(inp,strategy,canon)
        if smoke:
            chunks=smoke_chunks(chunks,qas)
        by_id=by_chunk_id(chunks)
        groups=_variants_for(strategy,qas,variants)
        for meta in metadata_options:
            for arm in ("bm25","minilm","bge_m3","rrf"):
                p = _matrix_path(out,strategy,meta,arm)
                obj = verify_condition(p,arm,strategy,meta,config_hash,groups,by_id)
                key = f"{strategy}__meta{int(meta)}__{arm}"
                original_score = obj["scores"]["original"]
                matrix[key] = {"condition_file":str(p.relative_to(out)),
                               "top_k":{k:v for k,v in original_score["top_k"].items() if k!="rows"},
                               "budget":{k:v for k,v in original_score["budget"].items() if k!="rows"},
                               "budget_tokens": original_score["budget_tokens"],
                               "budget_chunks":original_score["budget_chunks"],
                               "top5_context_tokens":original_score["top5_context_tokens"],
                               "top5_over_budget_rate":original_score["top5_over_budget_rate"],
                               "telemetry":obj["telemetry"]}
                if strategy=="legal_aware":
                    scores = obj["scores"]
                    pairs = {"article_only":("no_hint","article_only"),"instrument_only":("no_hint","instrument_only"),
                             "both":("no_hint","both"),"article_given_instrument":("instrument_only","both"),
                             "instrument_given_article":("article_only","both")}
                    contrasts={}
                    exclude_ids = audit_variants(variants)["ineligible_ids"]
                    for g,(left,right) in pairs.items():
                        a=scores[left]["top_k"]["rows"]; b=scores[right]["top_k"]["rows"]
                        stat=paired(a,b,key="hit5")
                        stat["delta_hit1"] = sum(int(y["hit1"])-int(x["hit1"]) for x,y in zip(a,b))/len(a)
                        stat["delta_mrr10"] = sum(y["mrr10"]-x["mrr10"] for x,y in zip(a,b))/len(a)
                        if exclude_ids and len(exclude_ids)<len(a):
                            stat["eligible_only_hit5"] = paired(a,b,key="hit5",exclude_ids=exclude_ids)
                        contrasts[g]=stat
                    hint_stats[key] = {"condition_file":str(p.relative_to(out)),"contrasts":contrasts,
                                       "cohort_audit":audit_variants(variants),
                                       "metrics":{g:{k:v for k,v in scores[g]["top_k"].items() if k!="rows"} for g in variants}}
                    if meta:
                        generation[arm] = obj["rankings"]["original"]
    canonical_ids = by_chunk_id(canon)
    for r in generation.values():
        validate_rankings(qas,r,canonical_ids)
    write_json(out/"retrieval_matrix.json",matrix)
    # Holm across the entire family of original frozen hint contrasts.
    pvals = {}
    for key,rec in hint_stats.items():
        for g,res in rec["contrasts"].items():
            p = res.get("p_value",res.get("p"))
            if p is None:
                raise ValueError("Paired metric has no p-value")
            pvals[key+"/"+g] = p
    write_json(out/"hint_contrasts.json",{"contrasts":hint_stats,"holm":holm(pvals)})
    write_json(out/"generation_rankings.json",generation)
    print("RETRIEVAL_DONE",flush=True)


def run_rerank(inp: Path, out: Path, *, smoke=False):
    import numpy as np
    import torch
    from huggingface_hub import HfApi
    from sentence_transformers import CrossEncoder
    inp,out=Path(inp),Path(out)
    qas=load_test(inp,smoke)
    by_id=by_chunk_id(canonical_corpus(inp))
    ranks_file=out/"generation_rankings.json"
    bases=read_json(ranks_file)
    for arm in ("bm25","bge_m3","rrf"):
        validate_rankings(qas,bases[arm],by_id)
    manifest_path=out/"rerank_manifest.json"
    revision = read_json(manifest_path)["reranker_revision"] if manifest_path.exists() else HfApi().model_info(RERANK_MODEL).sha
    if not revision:
        raise RuntimeError("Cannot resolve immutable reranker revision")
    config={"version":"controlled-v1","input_lock_sha256":sha(inp/"lock.json"),
            "implementation_sha256":sha(__file__),"rankings_sha256":sha(ranks_file),
            "smoke":smoke,"query_ids":[q["id"] for q in qas],"seed":SEED,
            "reranker":RERANK_MODEL,"reranker_revision":revision,"runtime":runtime_fingerprint(torch),
            "metrics_sha256":sha(Path(__file__).with_name("paper_v2_metrics.py")),
            "batch_size":32,"max_length":512,"pools":list(POOL_SIZES),"candidate_meta":True,
            "timing":"each pool measured independently; warmup each arm/pool; wall ms including pair build + predict + CUDA synchronization; excludes retrieval/index and metric IO",
            "reranker_truncation":"CrossEncoder pair truncation to 512 tokens (fixed for all arms; counts measured)"}
    stage_manifest(out,"rerank",config)
    config_hash=sha(manifest_path)
    torch.manual_seed(SEED)
    ce=CrossEncoder(RERANK_MODEL,revision=revision,device="cuda",max_length=512)
    texts={cid:format_passage(c,True) for cid,c in by_id.items()}
    summaries,pvals={},{}
    generation={}
    for arm in ("bm25","bge_m3","rrf"):
        for k in POOL_SIZES:
            key=f"{arm}_pool{k}"
            final=out/"rerank_conditions"/f"{key}.json"
            ckdir=out/"rerank_checkpoints"/key
            ckdir.mkdir(parents=True,exist_ok=True)
            if final.exists():
                rec=read_json(final)
                if (rec["arm"],rec["pool"],rec["manifest_sha256"])!=(arm,k,config_hash):
                    raise ValueError(f"Rerank checkpoint/configuration mismatch for {key}")
                validate_rankings(qas,rec["rankings"],by_id,depth=k)
            else:
                checkpoints={}
                # One atomic record per query means interrupted Colab runs resume.
                for i,q in enumerate(qas):
                    p=ckdir/f"{i:04d}.json"
                    if p.exists():
                        row=read_json(p)
                        if row["query_id"]!=q["id"] or row["before"]!=bases[arm][q["id"]][:k] or sorted(row["after"])!=sorted(row["before"]):
                            raise ValueError(f"Invalid rerank checkpoint {p}")
                        checkpoints[q["id"]]=row
                # Warm up identical model and batch shape in every arm/pool.
                if len(checkpoints)<len(qas):
                    q=qas[0]
                    pairs=[[nfc(q["question"]),texts[cid]] for cid in bases[arm][q["id"]][:k]]
                    ce.predict(pairs,batch_size=32,show_progress_bar=False)
                    torch.cuda.synchronize()
                before,after,ms=[],[],[]
                pair_tokens,pair_truncated=[],0
                for i,q in enumerate(qas):
                    qid=q["id"]
                    if qid in checkpoints:
                        row=checkpoints[qid]
                    else:
                        pool=bases[arm][qid][:k]
                        # Exact untruncated pair token lengths, excluded from timing.
                        lengths=[len(ce.tokenizer.encode(nfc(q["question"]),texts[cid],add_special_tokens=True,truncation=False)) for cid in pool]
                        torch.cuda.synchronize()
                        t0=time.perf_counter()
                        pairs=[[nfc(q["question"]),texts[cid]] for cid in pool]
                        scores=np.asarray(ce.predict(pairs,batch_size=32,show_progress_bar=False)).reshape(-1)
                        torch.cuda.synchronize()
                        latency=(time.perf_counter()-t0)*1000
                        if len(scores)!=k or not np.isfinite(scores).all():
                            raise ValueError("Reranker score count/nonfinite mismatch")
                        order=np.argsort(-scores,kind="stable")
                        row={"query_id":qid,"before":pool,"after":[pool[int(j)] for j in order],
                             "latency_ms":latency,"pair_tokens":lengths}
                        write_json(ckdir/f"{i:04d}.json",row)
                    before.append(row["before"])
                    after.append(row["after"])
                    ms.append(row["latency_ms"])
                    pair_tokens.extend(row["pair_tokens"])
                    pair_truncated+=sum(x>512 for x in row["pair_tokens"])
                    if (i+1)%10==0:
                        print(f"[rerank] {key}: {i+1}/{len(qas)}",flush=True)
                rb={q["id"]:r for q,r in zip(qas,before)}
                ra={q["id"]:r for q,r in zip(qas,after)}
                be=evaluate(qas,rb,by_id)
                af=evaluate(qas,ra,by_id)
                stat=paired(be["rows"],af["rows"],key="hit5")
                rec={"manifest_sha256":config_hash,"arm":arm,"model":RERANK_MODEL,"revision":revision,"pool":k,"before":be,"after":af,
                     "paired_hit5":stat,"rankings":ra,"latency_ms_per_query":ms,
                     "latency":summarize_lengths(ms),"pair_token_lengths":summarize_lengths(pair_tokens),
                     "pair_truncated_count":pair_truncated,"pair_truncated_rate":pair_truncated/max(1,len(pair_tokens))}
                write_json(final,rec)
            summaries[key]={k:v for k,v in rec.items() if k not in ("rankings","latency_ms_per_query")}
            p=rec["paired_hit5"].get("p_value",rec["paired_hit5"].get("p"))
            if p is None:
                raise ValueError("Paired metric has no p-value")
            pvals[key]=p
            if arm=="rrf" and k==50:
                generation["rrf_rerank"]=rec["rankings"]
    write_json(out/"rerank_summary.json",{"results":summaries,"holm":holm(pvals)})
    write_json(out/"generation_rerank_rankings.json",generation)
    del ce
    gc.collect()
    torch.cuda.empty_cache()
    print("RERANK_DONE",flush=True)

