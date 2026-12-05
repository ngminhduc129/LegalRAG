"""Audit frozen dev retrieval, Qwen grounding, and a single JSON recovery change."""

import argparse
import ast
import gzip
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

from study_clause_intro import read_jsonl, sha, write_json


def paired_binary(left, right, seed=42, draws=10_000):
    vectors = np.asarray([left, right], dtype=np.int8)
    diff = vectors[1] - vectors[0]
    gains, losses = int((diff == 1).sum()), int((diff == -1).sum())
    discordant = gains + losses
    p = min(1.0, 2 * sum(math.comb(discordant, k) for k in range(min(gains, losses) + 1)) / 2**discordant)
    indices = np.random.default_rng(seed).integers(0, len(diff), (draws, len(diff)))
    low, high = np.percentile(diff[indices].mean(axis=1), [2.5, 97.5])
    return {"questions": len(diff), "baseline_successes": int(vectors[0].sum()),
            "new_successes": int(vectors[1].sum()), "gains": gains, "losses": losses,
            "delta_percentage_points": float(diff.mean() * 100),
            "exact_mcnemar_p_two_sided": p, "paired_bootstrap_95_ci_percentage_points": [float(low * 100), float(high * 100)],
            "bootstrap_seed": seed, "bootstrap_draws": draws}


def saved_functions(path, names, bundle):
    """Load the audited pure functions from the exact Colab runner used."""
    code = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    nodes = [node for node in code.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in nodes} != set(names):
        raise ValueError("The archived runner is missing an audit function")
    environment = dict(re=re, json=json, unicodedata=unicodedata, inputs=bundle, use_parent=False)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), environment)
    return environment


def recover_json_prefix(raw):
    """Recover one complete object at the start, with a strict claim shape."""
    raw = re.sub(r"^\s*```(?:json)?\s*", "", raw.strip(), count=1, flags=re.I)
    try:
        body, end = json.JSONDecoder().raw_decode(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(body, dict) or set(body) != {"claims"}:
        return None
    if re.search(r'\{\s*"claims"\s*:', raw[end:]):
        return None
    claims = body["claims"]
    if not isinstance(claims, list) or len(claims) > 3:
        return None
    fields = {"text", "source", "document_id", "quote"}
    if any(not isinstance(c, dict) or set(c) != fields
           or any(not isinstance(v, str) or not v.strip() for v in c.values()) for c in claims):
        return None
    return claims


def quote_rate(predictions, chunks, normalize):
    total = matches = 0
    for row in predictions:
        for claim in row["claims"]:
            if not isinstance(claim, dict) or not isinstance(claim.get("quote"), str):
                continue
            quote = normalize(claim["quote"])
            if not quote:
                continue
            total += 1
            source = re.fullmatch(r"S([1-5])", str(claim.get("source", "")).strip())
            if source and int(source[1]) <= len(row["chunk_ids"]):
                key = row["chunk_ids"][int(source[1]) - 1]
                matches += quote in normalize(chunks[key]["content"])
    return {"literal_matches": matches, "generated_nonempty_quotes": total, "rate": matches / total if total else None}


def test_contract(env):
    row = {"query_id": "synthetic", "chunk_ids": ["fixture"], "claims": [], "outcome": "answered"}
    quote = "Cơ quan tổ chức lưu văn bản theo quy định."
    valid = {"text": "Cơ quan tổ chức lưu văn bản.", "source": "S1", "document_id": "fixture", "quote": quote}
    cases = [
        ("literal_quote", {}, "awaiting_nli"),
        ("one_word_changed", {"quote": quote.replace("lưu", "hủy")}, "quote_unverified"),
        ("fewer_than_six_words", {"quote": "lưu văn bản"}, "quote_unverified"),
        ("wrong_document_id", {"document_id": "other"}, "wrong_document"),
        ("source_outside_top5", {"source": "S6"}, "source_outside_context"),
    ]
    results = []
    for name, fields, expected in cases:
        observed = env["citation_audit"](dict(row, claims=[dict(valid, **fields)]))["claims"][0]["status"]
        results.append({"case": name, "expected": expected, "actual": observed, "passed": expected == observed})
    raw = json.dumps({"claims": [valid]}, ensure_ascii=False)
    json_cases = {
        "valid": (raw, True, True), "markdown_fence": ("```json\n" + raw + "\n```", True, True),
        "missing_brace": (raw[:-1], False, False), "tail_text": (raw + "\nLời giải thích.", False, True),
        "preface": ("Lời dẫn\n" + raw, False, False),
        "two_outputs": (raw + "\n" + raw, False, False),
    }
    for name, (content, baseline, recovered) in json_cases.items():
        parsed = env["prediction"](content, row)["outcome"] != "invalid_json"
        repaired = parsed or recover_json_prefix(content) is not None
        results.append({"case": name, "expected": [baseline, recovered], "actual": [parsed, repaired],
                        "passed": (baseline, recovered) == (parsed, repaired)})
    evidence = {"text":"Cơ quan thực hiện nghĩa vụ.", "status":"automated_support", "document_name":"Nguồn mẫu",
                "article":"Điều 1", "clause":"1", "point":None, "actual_document_id":"expired"}
    for status, expected in (("repealed", True), ("unknown", False)):
        answer = env["annotated_answer"]({"claims": [dict(evidence, source_status=status)]})
        observed = "hết hiệu lực" in answer
        results.append({"case": f"source_status_{status}", "expected_expired_warning": expected,
                        "actual_expired_warning": observed, "answer": answer, "passed": expected == observed})
    unknown = env["annotated_answer"]({"claims": [dict(evidence, source_status="unknown")]})
    explicit = "chưa xác minh" in unknown.lower() or "chưa rõ hiệu lực" in unknown.lower()
    results.append({"case":"source_status_unknown_explicit_warning","expected":True,
                    "actual":explicit,"answer":unknown,"passed":explicit})
    return results


def main(args):
    dense, hybrid, out = args.dense, args.hybrid, args.out
    out.mkdir(parents=True, exist_ok=True)
    if sha(args.original_test.read_bytes()) != args.test_sha:
        raise ValueError("Original test checksum differs")
    def arm(root, phase):
        name = root.name
        bundle = json.loads(gzip.decompress((root / f"{name}_dev_inputs.json.gz").read_bytes()))
        pred = read_jsonl(root / phase / f"{phase}_predictions.jsonl")
        audit = read_jsonl(root / phase / f"{phase}_citation_audit.jsonl")
        assert [r["chunk_ids"] for r in bundle["rows"]["dev"]] == [r["chunk_ids"] for r in pred]
        return bundle, pred, audit
    dense_bundle, dense_pred, dense_audit = arm(dense, "dev_base")
    hybrid_bundle, hybrid_pred, hybrid_audit = arm(hybrid, "dev_hybrid")
    previous = json.loads((hybrid / "generation_comparison.json").read_text(encoding="utf-8"))
    retrieval = json.loads((hybrid / "retrieval_comparison.json").read_text(encoding="utf-8"))
    gold = {row["query_id"]: row for row in retrieval["results"]["dense"]["per_query"]}
    path = dense / f"{dense.name}_colab.py"
    funcs = ("prediction", "normalized", "rendered_body", "citation_audit", "annotated_answer")
    local = saved_functions(path, funcs, dense_bundle)
    fixture = saved_functions(path, funcs, {"chunks": {"fixture": {
        "document_id":"fixture", "document_name":"Mẫu", "document_number":"mẫu", "article":"Điều 1",
        "clause":"1", "point":None, "page_start":1, "page_end":1, "status":"unknown",
        "content":"Cơ quan tổ chức lưu văn bản theo quy định.",
    }}})
    contract = test_contract(fixture)
    write_json(out / "generation_contract.json", {"runner_sha256":sha(path.read_bytes()), "cases":contract})
    cases = previous["cases"]
    assert [row["query_id"] for row in cases] == [r["query_id"] for r in dense_pred] == [r["query_id"] for r in hybrid_pred]
    significance = {
        "hit_at_5": paired_binary([r["dense_article_hit"] for r in cases], [r["hybrid_article_hit"] for r in cases]),
        "grounded_question": paired_binary([r["dense_supported"] for r in cases], [r["hybrid_supported"] for r in cases]),
        "hit_at_1": paired_binary(*[
            [any(x["document_id"] == ref["document_id"] and str(x["article"]).removeprefix("Điều ") == str(ref["article"])
                 for x in row["retrieved"][:1] for ref in row["relevant"])
             for row in retrieval["results"][arm]["per_query"]]
            for arm in ("dense", "hybrid_rrf")
        ]),
    }
    changed = [r for r in cases if not r["same_top5_order"]]
    significance["different_top5_order"] = len(changed)
    significance["different_top5_membership"] = sum(row["overlap_top5"] < 5 for row in retrieval["paired"])
    write_json(out / "paired_comparison.json", significance)

    focus, recovery = [], []
    for case, pred, audit in zip(cases, dense_pred, dense_audit, strict=True):
        row = gold[pred["query_id"]]
        if case["dense_article_hit"] and not case["dense_supported"]:
            focus.append({"query_id": pred["query_id"], "question": pred["question"], "generation": audit["outcome"],
                          "claim_status_counts": dict(Counter(c["status"] for c in audit["claims"])),
                          "relevant": row["relevant"], "retrieved": row["retrieved"],
                          "claim_audit": audit["claims"], "raw_model_output": pred["raw_model_output"]})
        if pred["outcome"] == "invalid_json":
            claims = recover_json_prefix(pred["raw_model_output"])
            entry = {"query_id": pred["query_id"], "repair": "strict_complete_prefix" if claims is not None else None,
                     "raw_model_output": pred["raw_model_output"], "dense_article_hit":case["dense_article_hit"]}
            if claims is not None:
                entry["audit_before_nli"] = local["citation_audit"](dict(pred, claims=claims, outcome="answered" if claims else "abstained"))
            recovery.append(entry)
    write_json(out / "dev_dense_diagnosis.json", {
        "queries": len(cases), "without_supported_claim": sum(not r["dense_supported"] for r in cases),
        "article_hit_but_without_supported_claim": len(focus), "outcomes": dict(Counter(r["generation"] for r in focus)),
        "claim_statuses": dict(Counter(c["status"] for r in focus for c in r["claim_audit"])), "cases":focus,
    })
    write_json(out / "json_recovery_trial.json", {
        "invalid_on_baseline":len(recovery), "recovered_json":sum(bool(r["repair"]) for r in recovery),
        "source_valid_quote_awaiting_nli":sum(c["status"]=="awaiting_nli" for r in recovery
                                              for c in r.get("audit_before_nli",{}).get("claims",[])),
        "cases":recovery,
    })
    write_json(out / "quote_rate.json", {
        arm: quote_rate(pred, bundle["chunks"], local["normalized"])
        for arm, pred, bundle in (("dense",dense_pred,dense_bundle),("hybrid_rrf",hybrid_pred,hybrid_bundle))
    })

    rng = random.Random(42)
    baseline_audits = dict(zip([r["query_id"] for r in dense_audit], dense_audit))
    hybrid_audits = dict(zip([r["query_id"] for r in hybrid_audit], hybrid_audit))
    review, arm_key = [], {}
    for number, row in enumerate(rng.sample(cases, 36), 1):
        qid = row["query_id"]
        pair = list(zip(("dense", "hybrid_rrf"), (baseline_audits[qid], hybrid_audits[qid])))
        rng.shuffle(pair)
        review_id = f"review_{number:02}"
        alternatives = []
        arm_key[review_id] = {}
        for letter, (arm, answer) in zip("AB", pair):
            bundle = dense_bundle if arm == "dense" else hybrid_bundle
            cited = [c for c in answer["claims"] if c["status"] == "automated_support"]
            alternatives.append({"answer_id": letter, "answer": answer["screened_answer"],
                                 "sources": [{**bundle["chunks"][c["chunk_id"]], "quote": c["quote"]}
                                             for c in cited],
                                 "rating": {"correct": None, "complete": None, "in_scope": None, "no_extra_claims": None}})
            arm_key[review_id][letter] = arm
        review.append({"review_id":review_id,"query_id":qid,"question":row["question"],
                       "gold_refs":gold[qid]["relevant"],"answers":alternatives})
    write_json(out / "faithfulness_blind_sample.json", {"seed":42, "size":len(review), "cases":review})
    write_json(out / "faithfulness_arm_key.json", arm_key)

    strata = {"kept": [], "rejected": []}
    for answer in dense_audit:
        row = gold[answer["query_id"]]
        for claim in answer["claims"]:
            key = claim.get("chunk_id")
            if key is None or not claim.get("text") or not claim.get("quote"):
                continue
            strata["kept" if claim["status"]=="automated_support" else "rejected"].append(
                {"question":row["question"],"claim":{f:claim.get(f) for f in ("text","source","cited_document_id","quote")},
                 "source_chunk":dense_bundle["chunks"][key],"reviewer_valid":None})
    labels=[(key, v) for key, values in strata.items() for v in rng.sample(values, min(len(values),20))]
    rng.shuffle(labels)
    ids=[f"filter_{i:02}" for i in range(1,len(labels)+1)]
    write_json(out / "filter_blind_sample.json", {"cases":[dict(v, review_id=i) for i, (_,v) in zip(ids,labels)]})
    write_json(out / "filter_arm_key.json", {"population_by_stratum":{k:len(v) for k,v in strata.items()},
                                           "labels":{i:k for i,(k,_) in zip(ids,labels)}})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("dense", "hybrid", "out", "original-test"):
        ap.add_argument(f"--{arg}", type=Path, required=True)
    ap.add_argument("--test-sha",required=True)
    main(ap.parse_args())
