"""Matched six-arm Qwen2.5 generation experiment on the frozen 300-query cohort.

This measures automatic source/quote entailment support, NOT legal correctness.
Every RAG arm uses the same deterministic top-five whole-evidence input budget.
The LLM-only baseline has no sources, so citation/claim support is not applicable.
No network/model downloads occur on module import; run_generation loads the pinned
models lazily. Use separate output directories for limited smoke vs full runs.
"""
from __future__ import annotations

import gc
import hashlib
import json
import os
import re
import time
import unicodedata
from collections import Counter
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Any, Callable

ARMS = ("llm_only", "bm25", "minilm", "bge_m3", "rrf", "rrf_rerank")
TOP_K = 5
DEFAULT_INPUT_BUDGET = 4096
MAX_NEW_TOKENS = 512
NLI_MAX_LENGTH = 512
SEED = 42
GENERATOR = "Qwen/Qwen2.5-7B-Instruct"
GENERATOR_REV = "a09a35458c702b33eeacc393d103063234e8bc28"
VERIFIER = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
VERIFIER_REV = "8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c"
NO_RAG_PROMPT = (
    "Bạn là trợ lý pháp luật lao động Việt Nam. Trả về đúng một đối tượng JSON "
    "tiếng Việt với khóa claims là một danh sách. Mỗi phần tử có khóa text là "
    "một nhận định ngắn trực tiếp trả lời câu hỏi. Trả lời ngay ý được hỏi, gồm "
    "đúng thời hạn, mức tiền hoặc đối tượng nếu câu hỏi yêu cầu. Giữ điều kiện, "
    "ngoại lệ và đơn vị quyết định câu trả lời. Bỏ nhận định ngoài phạm vi câu "
    "hỏi. Tối đa ba nhận định. Nếu không đủ chắc chắn, trả về {\"claims\":[]}. "
    "Không tạo mã nguồn hoặc trích dẫn giả."
)


def _nfc(value: Any) -> str:
    return unicodedata.normalize("NFC", str(value or ""))


def _norm_ws(value: Any) -> str:
    return re.sub(r"\s+", " ", _nfc(value)).strip().casefold()


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _fingerprint(value: Any) -> str:
    return hashlib.sha256(_json_bytes(value)).hexdigest()


def _file_hash(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _atomic_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def _source_block(chunk: dict, index: int) -> str:
    header = (f"[S{index}] document_id={chunk.get('document_id')} | "
              f"{chunk.get('article')} | Khoản {chunk.get('clause')} | "
              f"Điểm {chunk.get('point')} | status={chunk.get('status', 'unknown')}")
    return header + "\n" + str(chunk.get("content") or "")


def _messages(question: str, supplied_ids: list[str] | None, by_id: dict[str, dict],
              prompt: str) -> list[dict[str, str]]:
    question = _nfc(question)
    if supplied_ids is None:
        return [{"role": "system", "content": NO_RAG_PROMPT},
                {"role": "user", "content": f"Câu hỏi: {question}"}]
    blocks = [_source_block(by_id[cid], i) for i, cid in enumerate(supplied_ids, 1)]
    text = "\n\n".join(blocks + [f"Câu hỏi: {question}"])
    return [{"role": "system", "content": prompt},
            {"role": "user", "content": text}]


def plan_context(question: str, candidate_ids: list[str] | None,
                 by_id: dict[str, dict], prompt: str,
                 count_tokens: Callable[[list[dict[str, str]]], int],
                 input_budget: int = DEFAULT_INPUT_BUDGET) -> dict:
    """Admit complete evidence from the original top five, in rank order.

    If a candidate does not fit, skip it and continue through the remaining
    top five. Never silently truncate evidence or backfill ranks below five.
    The exact serialized chat token count includes prompt, headers, and question.
    """
    if input_budget <= 0:
        raise ValueError("input_budget must be positive")
    candidates = None if candidate_ids is None else candidate_ids[:TOP_K]
    if candidates is not None:
        if len(candidates) != len(set(candidates)):
            raise ValueError("Duplicate top-five candidate IDs")
        missing = [cid for cid in candidates if cid not in by_id]
        if missing:
            raise ValueError(f"Unknown canonical chunk IDs: {missing}")
    supplied = None if candidates is None else []
    msgs = _messages(question, supplied, by_id, prompt)
    tokens = int(count_tokens(msgs))
    base_tokens = tokens
    omitted = []
    base_overflow = tokens > input_budget
    if candidates is not None:
        for cid in candidates:
            if base_overflow:
                omitted.append({"chunk_id": cid, "reason": "base_prompt_over_budget"})
                continue
            trial = supplied + [cid]
            trial_msgs = _messages(question, trial, by_id, prompt)
            trial_tokens = int(count_tokens(trial_msgs))
            if trial_tokens <= input_budget:
                supplied, msgs, tokens = trial, trial_msgs, trial_tokens
            else:
                omitted.append({"chunk_id": cid, "reason": "whole_chunk_over_budget",
                                "candidate_input_tokens": trial_tokens})
    return {"messages": msgs, "candidate_chunk_ids": candidates, "chunk_ids": supplied,
            "omitted_chunks": omitted, "input_tokens": tokens,
            "base_prompt_tokens": base_tokens, "base_overflow": base_overflow}


def _claim_payload(raw_claim: Any, status: str, **details: Any) -> dict:
    # Preserve every raw claim, including invalid claims and citation failures.
    result = {"status": status, "raw_claim": raw_claim, **details}
    if isinstance(raw_claim, dict):
        result["text"] = raw_claim.get("text")
        if "source" in raw_claim:
            result["source"] = raw_claim["source"]
        if "quote" in raw_claim:
            result["quote"] = raw_claim["quote"]
    return result


def verify_output(raw: str, supplied_ids: list[str] | None, by_id: dict[str, dict],
                  nli_batch: Callable[[list[dict[str, str]]], list[dict]],
                  threshold: float = 0.80,
                  nli_token_count: Callable[[str, str], int] | None = None
                  ) -> tuple[str, list[dict]]:
    """Apply the frozen v1 source/quote checks plus pinned entailment scoring.

    Only admitted full chunks are visible to the verifier. NLI support is an
    automated evidence-consistency signal; it is not legal accuracy, completeness,
    authoritative validity, or human judgement.
    """
    try:
        match = re.search(r"\{.*\}", raw, re.S)
        parsed = json.loads(match.group(0) if match else raw)
        claims = parsed["claims"]
        if not isinstance(claims, list):
            raise ValueError("claims must be a list")
    except (ValueError, KeyError, TypeError):
        return "invalid_json", []
    if not claims:
        return "abstained", []
    audited: list[dict] = []
    queue: list[dict] = []
    queued_indices: list[int] = []
    for claim in claims:
        if not isinstance(claim, dict) or not isinstance(claim.get("text"), str) or not claim["text"].strip():
            audited.append(_claim_payload(claim, "invalid_claim"))
            continue
        if supplied_ids is None:
            audited.append(_claim_payload(claim, "no_rag_claim"))
            continue
        src = str(claim.get("source", "")).strip()
        source_match = re.fullmatch(r"S([1-5])", src)
        if not source_match or int(source_match.group(1)) > len(supplied_ids):
            audited.append(_claim_payload(claim, "source_outside_context"))
            continue
        chunk = by_id[supplied_ids[int(source_match.group(1)) - 1]]
        fields = {"chunk_id": chunk["chunk_id"], "actual_document_id": chunk.get("document_id"),
                  "article": chunk.get("article"), "clause": chunk.get("clause"),
                  "point": chunk.get("point")}
        if str(claim.get("document_id", "")).strip() != chunk.get("document_id"):
            audited.append(_claim_payload(claim, "wrong_document",
                                          cited_document_id=claim.get("document_id"), **fields))
            continue
        quote = str(claim.get("quote", "")).strip()
        if len(quote.split()) < 6 or _norm_ws(quote) not in _norm_ws(chunk.get("content", "")):
            audited.append(_claim_payload(claim, "quote_unverified", **fields))
            continue
        if nli_token_count and nli_token_count(quote, claim["text"]) > NLI_MAX_LENGTH:
            audited.append(_claim_payload(claim, "needs_review", reason="nli_token_overflow", **fields))
            continue
        queued_indices.append(len(audited))
        audited.append(_claim_payload(claim, "needs_review", **fields))
        queue.append({"text": quote, "text_pair": claim["text"]})
    if queue:
        results = nli_batch(queue)
        if not isinstance(results, list) or len(results) != len(queue):
            raise ValueError("NLI output count does not match verified claims")
        for idx, result in zip(queued_indices, results):
            label = str(result["label"]).lower()
            score = float(result["score"])
            if "entail" in label and score >= threshold:
                status = "automated_support"
            elif "contra" in label and score >= threshold:
                status = "automated_contradiction"
            else:
                status = "needs_review"
            audited[idx].update(status=status, nli_label=label, nli_score=score)
    return "answered", audited


def support_flags(arm: str, outcome: str, claims: list[dict]) -> tuple[bool | None, bool | None]:
    if arm == "llm_only":
        return None, None
    flags = [c.get("status") == "automated_support" for c in claims]
    return bool(outcome == "answered" and any(flags)), bool(outcome == "answered" and flags and all(flags))


def _percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    values = sorted(values)
    pos = (len(values) - 1) * q
    low = int(pos)
    alpha = pos - low
    return round(values[low] * (1.0 - alpha) + values[min(low + 1, len(values) - 1)] * alpha, 4)


def summarize_arm(arm: str, rows: list[dict], expected_n: int) -> dict:
    n = len(rows)
    outcomes = Counter(r["outcome"] for r in rows)
    statuses = Counter(c["status"] for r in rows for c in r["claims"])
    total_claims = sum(statuses.values())
    result = {"arm": arm, "expected_n": expected_n, "n": n,
              "complete": n == expected_n, "outcomes": dict(outcomes),
              "claim_status": dict(statuses), "total_claims": total_claims,
              "answer_rate": outcomes["answered"] / n if n else None,
              "abstention_rate": outcomes["abstained"] / n if n else None,
              "invalid_json_rate": outcomes["invalid_json"] / n if n else None,
              "context_overflow_rate": outcomes["context_overflow"] / n if n else None,
              "support_applicable": arm != "llm_only",
              "support_caveat": "Automated source/quote/NLI support; not legal correctness."}
    if arm == "llm_only":
        result.update(questions_with_automated_support=None, questions_all_claims_supported=None,
                      support_any_rate=None, support_all_rate=None, claim_support_rate=None,
                      supported_claims=None, supplied_chunks=None, omitted_chunks=None)
    else:
        any_count = sum(r["support_any"] is True for r in rows)
        all_count = sum(r["support_all"] is True for r in rows)
        sup_claims = statuses["automated_support"]
        result.update(questions_with_automated_support=any_count,
                      questions_all_claims_supported=all_count,
                      support_any_rate=any_count / n if n else None,
                      support_all_rate=all_count / n if n else None,
                      claim_support_rate=sup_claims / total_claims if total_claims else None,
                      supported_claims=sup_claims,
                      supplied_chunks=sum(len(r["chunk_ids"]) for r in rows),
                      omitted_chunks=sum(len(r["omitted_chunks"]) for r in rows))
    for key in ("input_tokens", "generation_ms", "verification_ms", "latency_ms"):
        vals = [float(r[key]) for r in rows if r.get(key) is not None]
        result[key + "_p50"] = _percentile(vals, .50)
        result[key + "_p95"] = _percentile(vals, .95)
        result[key + "_max"] = max(vals, default=None)
    if arm != "llm_only":
        for kind in ("candidate_retrieval", "supplied_retrieval"):
            joint = Counter()
            for row in rows:
                hit = bool(row[kind]["hit5"])
                sup = row["support_any"] is True
                joint[f"retrieval_{'hit' if hit else 'miss'}__support_{'yes' if sup else 'no'}"] += 1
            result[kind + "_strict_hit5_support_joint"] = {
                f"retrieval_{a}__support_{b}": joint[f"retrieval_{a}__support_{b}"]
                for a in ("hit", "miss") for b in ("yes", "no")
            }
    return result


def _checkpoint_rows(path: Path, fingerprint: str, expected_ids: set[str], arm: str) -> list[dict]:
    """Read a checkpoint. Recover only an incomplete final line, preserving its bytes."""
    if not path.exists():
        return []
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    rows = []
    seen = set()
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            row = json.loads(line.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            # A power loss mid-write can leave a partial final line. Keep a
            # backup before repairing the new v2 output file.
            if i != len(lines) - 1 or line.endswith(b"\n"):
                raise ValueError(f"Corrupt checkpoint line {i+1} in {path}") from exc
            backup = path.with_name("interrupted_tail_" + hashlib.sha256(line).hexdigest()[:16] + ".bin")
            if not backup.exists():
                backup.write_bytes(line)
            temp = path.with_name(path.name + ".recover")
            temp.write_bytes(b"".join(lines[:i]))
            temp.replace(path)
            break
        qid = row.get("query_id")
        if row.get("fingerprint") != fingerprint or row.get("arm") != arm:
            raise ValueError(f"Incompatible record in {path}; choose a new output folder")
        if qid not in expected_ids or qid in seen:
            raise ValueError(f"Unexpected/duplicate ID {qid!r} in {path}")
        # Refuse to silently resume legacy or malformed records.
        required = {"query_id", "outcome", "claims", "chunk_ids", "omitted_chunks", "input_tokens",
                    "support_any", "support_all", "raw_output", "candidate_retrieval",
                    "supplied_retrieval", "supplied_sources", "serialized_prompt_sha256"}
        if required - row.keys():
            raise ValueError(f"Incomplete record {qid!r} in {path}")
        seen.add(qid)
        rows.append(row)
    # A fully parsed last record without newline still needs a delimiter before append.
    if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
        with path.open("ab") as handle:
            handle.write(b"\n")
    return rows


def _prepare_arm(arm_dir: Path, manifest: dict) -> list[dict]:
    arm_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = arm_dir / "manifest.json"
    pred_path = arm_dir / "predictions.jsonl"
    if manifest_path.exists():
        prior = _read_json(manifest_path)
        if prior != manifest:
            raise ValueError(f"Checkpoint configuration mismatch in {arm_dir}; use a new out directory")
    else:
        if pred_path.exists() and pred_path.stat().st_size:
            raise ValueError(f"Existing predictions have no manifest: {pred_path}")
        _atomic_json(manifest_path, manifest)
    return _checkpoint_rows(pred_path, manifest["fingerprint"], set(manifest["query_ids"]), manifest["arm"])


def _validated_candidates(arm: str, qas: list[dict], rank_maps: dict, by_id: dict) -> dict | None:
    if arm == "llm_only":
        return None
    if arm not in rank_maps:
        raise ValueError(f"Missing ranking arm {arm}; finish retrieval/rerank first")
    mapping = rank_maps[arm]
    result = {}
    for q in qas:
        qid = q["id"]
        ranked = mapping.get(qid)
        if not isinstance(ranked, list) or len(ranked) < TOP_K:
            raise ValueError(f"Arm {arm}, {qid!r}: need at least {TOP_K} ranked canonical chunks")
        top = ranked[:TOP_K]
        if len(set(top)) != TOP_K or any(cid not in by_id for cid in top):
            raise ValueError(f"Arm {arm}, {qid!r}: duplicate or unknown canonical chunk ID")
        result[qid] = top
    return result


def _validate_locked_inputs(inp: Path, lock: dict) -> dict:
    """Require the exact v1 pinned revisions; independently verify locked inputs."""
    required = {
        "generator": GENERATOR, "generator_revision": GENERATOR_REV,
        "verifier": VERIFIER, "nli_revision": VERIFIER_REV, "seed": SEED,
    }
    for key, value in required.items():
        if lock.get(key) != value:
            raise ValueError(f"Locked {key} differs from the required matched experiment")
    if float(lock["semantic_threshold"]) != 0.80:
        raise ValueError("Locked NLI threshold is not 0.80")
    actual_prompt_hash = hashlib.sha256(lock["prompt"].encode("utf-8")).hexdigest()
    if actual_prompt_hash != lock["prompt_sha256"]:
        raise ValueError("Locked prompt SHA-256 mismatch")
    hashes = {}
    for name in ("corpus_v1.jsonl", "gold_qa.jsonl"):
        actual = _file_hash(inp / name)
        if actual != lock.get("files_sha256", {}).get(name):
            raise ValueError(f"Missing or mismatched locked SHA-256 for {name}")
        hashes[name] = actual
    return hashes


def _read_rank_maps(out: Path) -> dict:
    result = {}
    base = out / "generation_rankings.json"
    rerank = out / "generation_rerank_rankings.json"
    if base.exists():
        payload = _read_json(base)
        result.update({key: payload[key] for key in ("bm25", "minilm", "bge_m3", "rrf") if key in payload})
    if rerank.exists():
        payload = _read_json(rerank)
        if "rrf_rerank" in payload:
            result["rrf_rerank"] = payload["rrf_rerank"]
    return result


def _runtime_metadata(torch: Any) -> dict:
    packages = {name: package_version(name) for name in
                ("torch", "transformers", "accelerate", "bitsandbytes", "sentencepiece")}
    return {"gpu": torch.cuda.get_device_name(0), "packages": packages}


def _load_models(torch: Any, lock: dict):
    from transformers import (AutoModelForCausalLM, AutoModelForSequenceClassification,
                              AutoTokenizer, BitsAndBytesConfig, pipeline)

    setup = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                bnb_4bit_use_double_quant=True,
                                bnb_4bit_compute_dtype=torch.float16)
    tok = AutoTokenizer.from_pretrained(lock["generator"], revision=lock["generator_revision"])
    model = AutoModelForCausalLM.from_pretrained(
        lock["generator"], revision=lock["generator_revision"],
        quantization_config=setup, device_map="auto",
    )
    model.eval()
    nli_tok = AutoTokenizer.from_pretrained(lock["verifier"], revision=lock["nli_revision"])
    nli_model = AutoModelForSequenceClassification.from_pretrained(
        lock["verifier"], revision=lock["nli_revision"])
    nli_model.eval()
    labels = [str(x).lower() for x in nli_model.config.id2label.values()]
    if not any("entail" in x for x in labels) or not any("contra" in x for x in labels):
        raise ValueError(f"Pinned NLI model does not expose expected entailment/contradiction labels: {labels}")
    nli = pipeline("text-classification", model=nli_model, tokenizer=nli_tok, device=0,
                   truncation=True, max_length=NLI_MAX_LENGTH)
    return tok, model, nli_tok, nli


def _paired_summary(rows_by_arm: dict[str, list[dict]], n: int) -> dict:
    from paper_v2_metrics import paired, holm

    # Fixed comparisons. LLM-only has no support scores, so it is deliberately
    # excluded from automated-support significance tests.
    comparisons = [("bm25", "minilm"), ("bm25", "bge_m3"), ("bm25", "rrf"),
                   ("rrf", "rrf_rerank")]
    tests, pvalues = {}, {}
    for metric in ("support_any", "support_all"):
        for aa, bb in comparisons:
            if len(rows_by_arm.get(aa, [])) != n or len(rows_by_arm.get(bb, [])) != n:
                continue
            key = f"{aa}_vs_{bb}/{metric}"
            record = paired(rows_by_arm[aa], rows_by_arm[bb], key=metric)
            tests[key] = record
            pval = record.get("p_value", record.get("mcnemar_p"))
            if pval is None:
                raise ValueError("paired() did not return a McNemar p-value")
            pvalues[key] = float(pval)
    return {"tests": tests, "holm_adjusted_p_values": holm(pvalues) if pvalues else {},
            "family": "all completed pre-specified retrieval-augmented arm/metric comparisons"}


def run_generation(inp: Path, out: Path, *, arms: list[str] | None = None,
                   max_questions: int | None = None, input_budget: int = DEFAULT_INPUT_BUDGET) -> dict:
    """Run matched generation arms. Resume only checkpoints with identical fingerprints."""
    inp, out = Path(inp), Path(out)
    selected = list(ARMS if arms is None else arms)
    if not selected or len(selected) != len(set(selected)) or any(a not in ARMS for a in selected):
        raise ValueError(f"Choose unique generation arm names from {ARMS}")
    if not 1 <= input_budget <= 32768 - MAX_NEW_TOKENS:
        raise ValueError("Input budget must leave 512 tokens within the 32768-token model context")
    lock = _read_json(inp / "lock.json")
    input_hashes = _validate_locked_inputs(inp, lock)
    qas_all = [q for q in _read_jsonl(inp / "gold_qa.jsonl") if q.get("split") == "test"]
    if len(qas_all) != 300 or len({q["id"] for q in qas_all}) != 300:
        raise ValueError("Locked test cohort must contain 300 unique IDs")
    if max_questions is not None and not 1 <= max_questions <= len(qas_all):
        raise ValueError("max_questions must be between 1 and 300")
    qas = qas_all[:max_questions] if max_questions is not None else qas_all
    qids = [q["id"] for q in qas]
    chunks = [c for c in _read_jsonl(inp / "corpus_v1.jsonl") if c.get("retrieval_eligible", True)]
    by_id = {c["chunk_id"]: c for c in chunks}
    if len(by_id) != len(chunks):
        raise ValueError("Canonical corpus contains duplicate chunk IDs")
    ranks = _read_rank_maps(out)
    # Check every selected arm before allocating costly GPU models.
    candidate_maps = {a: _validated_candidates(a, qas, ranks, by_id) for a in selected}
    from paper_v2_metrics import evaluate
    import numpy as np
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU required (Colab T4 recommended)")
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    runtime = _runtime_metadata(torch)
    base = {"protocol": "generation_v2_whole_top5_budget", "source_sha256": _file_hash(Path(__file__)),
            "input_sha256": input_hashes, "question_sha256": _fingerprint(qas), "query_ids": qids,
            "generator": lock["generator"], "generator_revision": lock["generator_revision"],
            "verifier": lock["verifier"], "nli_revision": lock["nli_revision"],
            "rag_prompt_sha256": lock["prompt_sha256"],
            "no_rag_prompt_sha256": hashlib.sha256(NO_RAG_PROMPT.encode("utf-8")).hexdigest(),
            "seed": SEED, "threshold": lock["semantic_threshold"], "top_k": TOP_K,
            "input_budget": input_budget, "max_new_tokens": MAX_NEW_TOKENS,
            "nli_max_length": NLI_MAX_LENGTH, "quantization": "NF4 double quant FP16",
            "do_sample": False, "batch_size_generation": 1, "batch_size_nli": 8,
            "runtime": runtime, "cohort": "frozen_test_300" if len(qas) == 300 else "smoke_prefix"}
    base_hash = _fingerprint(base)
    gen_root = out / "generation_v2"
    rows_by_arm, manifests = {}, {}
    for arm in ARMS:
        # Integrate completed compatible arms when resuming one arm only.
        if arm not in selected and not (gen_root / arm / "manifest.json").exists():
            continue
        if arm not in candidate_maps:
            candidate_maps[arm] = _validated_candidates(arm, qas, ranks, by_id)
        manifest = {"arm": arm, "base_fingerprint": base_hash, "base": base, "query_ids": qids,
                    "candidate_rankings_sha256": _fingerprint(candidate_maps[arm])}
        manifest["fingerprint"] = _fingerprint(manifest)
        manifests[arm] = manifest
        rows_by_arm[arm] = _prepare_arm(gen_root / arm, manifest)
        for row in rows_by_arm[arm]:
            qid = row["query_id"]
            expected = None if candidate_maps[arm] is None else candidate_maps[arm][qid]
            if row.get("candidate_chunk_ids") != expected:
                raise ValueError(f"Checkpoint candidate IDs changed for {arm}/{qid}")
            supplied = row.get("chunk_ids")
            if (expected is None and supplied is not None or expected is not None and
                    (supplied is None or [cid for cid in expected if cid in supplied] != supplied)):
                raise ValueError(f"Checkpoint supplied IDs do not form an in-order candidate subset for {arm}/{qid}")
    needed = [a for a in selected if len(rows_by_arm[a]) < len(qas)]

    def write_summary():
        summaries = {}
        for arm, rows in rows_by_arm.items():
            summary = summarize_arm(arm, rows, len(qas))
            _atomic_json(gen_root / arm / "metrics.json", summary)
            summaries[arm] = summary
        report = {"base": base, "base_fingerprint": base_hash, "expected_arms": list(ARMS),
                  "arms": summaries, "all_arms_complete": all(summaries.get(a, {}).get("complete") for a in ARMS),
                  "paired": _paired_summary(rows_by_arm, len(qas)),
                  "limitations": ["Frozen historically used test set; not an independent holdout.",
                                  "Input budget may omit oversized evidence; same policy is used for all RAG arms.",
                                  "NLI support is not legal correctness, validity, or completeness.",
                                  "LLM-only has no citation/claim support score; human scoring is not performed."]}
        _atomic_json(out / "generation_summary.json", report)
        return report

    if not needed:
        return write_summary()

    print(f"Generation v2: {len(qas)} questions, {input_budget} total input tokens, arms={needed}", flush=True)
    tok, model, nli_tok, nli = _load_models(torch, lock)

    def rendered(msgs):
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

    def count_tokens(msgs):
        return len(tok(rendered(msgs), truncation=False, add_special_tokens=False)["input_ids"])

    def count_nli(quote, claim):
        return len(nli_tok(quote, claim, add_special_tokens=True, truncation=False)["input_ids"])

    def nli_batch(queue):
        return nli(queue, batch_size=8)

    fsync_warned = False
    try:
        for arm in needed:
            rows = rows_by_arm[arm]
            done = {r["query_id"] for r in rows}
            candidate_map = candidate_maps[arm]
            arm_dir = gen_root / arm
            print(f"{arm}: resuming {len(done)}/{len(qas)}", flush=True)
            with (arm_dir / "predictions.jsonl").open("a", encoding="utf-8", newline="\n") as pf:
                for q in qas:
                    qid = q["id"]
                    if qid in done:
                        continue
                    t_start = time.perf_counter()
                    cids = None if candidate_map is None else candidate_map[qid]
                    plan = plan_context(q["question"], cids, by_id, lock["prompt"], count_tokens, input_budget)
                    record = {"arm": arm, "fingerprint": manifests[arm]["fingerprint"], "query_id": qid,
                              "question": q["question"], "candidate_chunk_ids": plan["candidate_chunk_ids"],
                              "chunk_ids": plan["chunk_ids"], "omitted_chunks": plan["omitted_chunks"],
                              "input_tokens": plan["input_tokens"], "base_prompt_tokens": plan["base_prompt_tokens"],
                              "generation_ms": None, "verification_ms": None, "raw_output": None}
                    if cids is None:
                        record.update(candidate_retrieval=None, supplied_retrieval=None, supplied_sources=None)
                    else:
                        record["candidate_retrieval"] = evaluate([q], {qid: cids}, by_id)["rows"][0]
                        record["supplied_retrieval"] = evaluate([q], {qid: plan["chunk_ids"]}, by_id)["rows"][0]
                        record["supplied_sources"] = [
                            {"source": f"S{i}", "chunk_id": cid,
                             "document_id": by_id[cid].get("document_id"),
                             "article": by_id[cid].get("article"),
                             "clause": by_id[cid].get("clause"),
                             "point": by_id[cid].get("point"),
                             "content_sha256": hashlib.sha256(str(by_id[cid].get("content") or "").encode("utf-8")).hexdigest(),
                             "source_block_sha256": hashlib.sha256(_source_block(by_id[cid], i).encode("utf-8")).hexdigest()}
                            for i, cid in enumerate(plan["chunk_ids"], 1)
                        ]
                    record["serialized_prompt_sha256"] = hashlib.sha256(rendered(plan["messages"]).encode("utf-8")).hexdigest()
                    if plan["base_overflow"]:
                        outcome, audited = "context_overflow", []
                    else:
                        enc = tok(rendered(plan["messages"]), return_tensors="pt", add_special_tokens=False,
                                  truncation=False)
                        if int(enc["input_ids"].shape[1]) != plan["input_tokens"]:
                            raise RuntimeError("Prompt token count changed between context admission and generation")
                        enc = {key: val.to(model.device) for key, val in enc.items()}
                        torch.cuda.synchronize()
                        tg = time.perf_counter()
                        with torch.inference_mode():
                            output = model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
                        torch.cuda.synchronize()
                        record["generation_ms"] = (time.perf_counter() - tg) * 1000
                        raw = tok.decode(output[0][plan["input_tokens"]:], skip_special_tokens=True)
                        record["raw_output"] = raw
                        tv = time.perf_counter()
                        outcome, audited = verify_output(raw, plan["chunk_ids"], by_id, nli_batch,
                                                         float(lock["semantic_threshold"]), count_nli)
                        torch.cuda.synchronize()
                        record["verification_ms"] = (time.perf_counter() - tv) * 1000
                        del output, enc
                    support_any, support_all = support_flags(arm, outcome, audited)
                    record.update(outcome=outcome, claims=audited, support_any=support_any,
                                  support_all=support_all, latency_ms=(time.perf_counter() - t_start) * 1000)
                    pf.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
                    pf.flush()
                    # Keep a durable record on a mounted Drive when supported.
                    try:
                        os.fsync(pf.fileno())
                    except OSError as exc:
                        if not fsync_warned:
                            print(f"Checkpoint fsync unavailable; flush completed: {exc}", flush=True)
                            fsync_warned = True
                    rows.append(record)
                    if len(rows) % 10 == 0:
                        print(f"  {arm}: {len(rows)}/{len(qas)}", flush=True)
            write_summary()
            print(f"  DONE {arm}: {len(rows)}/{len(qas)}", flush=True)
    finally:
        del nli, nli_tok, model, tok
        gc.collect()
        torch.cuda.empty_cache()
    return write_summary()

