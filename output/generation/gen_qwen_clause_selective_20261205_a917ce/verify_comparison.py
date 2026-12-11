import argparse
import gzip
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

def decode(blob):
    return json.loads(blob.decode("utf-8"))

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def rows(blob):
    return [json.loads(s) for s in blob.decode("utf-8").splitlines() if s]

def load_phase(root, phase, plan):
    name = root.name
    path = root / f"{name}_{phase}.zip"
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        config_data = z.read(f"config_{phase}.json")
        metrics_data = z.read(f"metrics_{phase}.json")
        config = decode(config_data)
        summary = decode(metrics_data)["splits"][phase]
        preds = rows(z.read(f"{phase}_predictions.jsonl"))
        audit = rows(z.read(f"{phase}_citation_audit.jsonl"))
        log = z.read("run.log").decode("utf-8")
    assert config["run_id"] == name and config["device"].endswith("T4")
    assert "NF4 4-bit" in config["quantization"] and not config["sampling"]
    planned_keys = [r["query_id"] for r in plan]
    assert planned_keys == [r["query_id"] for r in preds] == [r["query_id"] for r in audit]
    assert [r["chunk_ids"] for r in preds] == [r["chunk_ids"] for r in plan]
    assert [r["question"] for r in preds] == [r["question"] for r in plan]
    assert summary["queries"] == len(plan) and len({r["query_id"] for r in plan}) == len(plan)
    assert f"{phase} audited {len(plan)}" in log
    assert summary["with_supported_claim"] == sum(has_support(a) for a in audit)
    for p, a in zip(preds, audit):
        assert len(p["claims"]) == len(a["claims"])
        for c in a["claims"]:
            if c["status"] == "automated_support":
                assert c["cited_document_id"].strip() == c["actual_document_id"]
                assert c["chunk_id"] in p["chunk_ids"]
                assert c["nli"]["entailment"] >= config["semantic_threshold"]
    return config, summary, preds, audit, {"config_sha256": digest(config_data), "metrics_sha256": digest(metrics_data)}

def has_support(audit):
    return any(c["status"] == "automated_support" for c in audit["claims"])

def analyze(root, split, original_test):
    blob = gzip.decompress((root / f"{root.name}_{split}_inputs.json.gz").read_bytes())
    content = decode(blob)
    plan = content["rows"][split]
    assert all(set(row) == {"query_id", "question", "chunk_ids"} for row in plan)
    left, right = (f"{split}_base", f"{split}_selective")
    base, select = (load_phase(root, name, plan) for name in (left, right))
    for key in base[0]:
        if key != "context_policy":
            assert base[0][key] == select[0][key], key
    assert base[0]["input_sha256"] == digest(blob)
    assert base[0]["context_policy"] == "point_only"
    assert select[0]["context_policy"] == "prepend_selective_clause_intro"
    links = content["clause_parents"]
    flags = Counter()
    cases = []
    for q, ba, sa in zip(plan, base[3], select[3]):
        changed = any(k in links for k in q["chunk_ids"])
        before, after = has_support(ba), has_support(sa)
        flags[f"{'changed' if changed else 'unchanged'}_{int(before)}_{int(after)}"] += 1
        cases.append({"query_id": q["query_id"], "question": q["question"], "changed": changed,
                      "base_supported": before, "selective_supported": after,
                      "intro_sources": {k: links[k]["reasons"] for k in q["chunk_ids"] if k in links}})
    papers = {left: base[1], right: select[1]}
    outcome = {"run_id": root.name, "split": split, "paired_counts": flags, "metrics": papers, "cases": cases,
               "retrieval": content["retrieval"][split]}
    source_sha = digest(original_test.read_bytes())
    assert source_sha == "858f2ccd8b5441a6a1cee3d2f6b4359492c97a65083994fb211e6b888b51ec90"
    if split == "holdout":
        expected = {a["id"]:a for a in rows((root / "holdout_qa.jsonl").read_bytes())}
        assert set(expected) == {r["query_id"] for r in cases}
        assert all(expected[r["query_id"]]["question"] == r["question"] for r in cases)
        assert digest((root / "holdout_qa.jsonl").read_bytes()) == content["retrieval"][split]["qa_sha256"]
        article_hits = clause_hits = point_hits = 0
        for r, q in zip(cases, plan):
            ref = expected[r["query_id"]]["relevant"][0]
            selected = [content["chunks"][k] for k in q["chunk_ids"]]
            article = [c for c in selected if c["document_id"] == ref["document_id"]
                       and str(c["article"]).removeprefix("Điều ") == ref["article"]]
            clause = [c for c in article if c["clause"] == ref["clause"]]
            point = [c for c in clause if c["point"] == ref["point"]]
            r.update(reference=ref, expected=expected[r["query_id"]]["reference_answer"],
                     article_at_5=bool(article), clause_at_5=bool(clause), point_at_5=bool(point))
            article_hits += bool(article)
            clause_hits += bool(clause)
            point_hits += bool(point)
        outcome["retrieval_hits"] = {"correct_article_at_5": article_hits, "exact_clause_at_5": clause_hits,
                                     "exact_point_at_5_including_null": point_hits, "questions": len(cases)}
    path = root / f"{split}_comparison.json"
    with path.open("x", encoding="utf-8") as stream:
        json.dump(outcome, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"paired_counts": flags, "metrics": papers,
                      "retrieval_hits": outcome.get("retrieval_hits")}, ensure_ascii=False, indent=2))
    if split == "dev":
        holdout = gzip.decompress((root / f"{root.name}_holdout_inputs.json.gz").read_bytes())
        retrieval = content["retrieval"]["dev"]
        data = {
            "run_id": root.name, "dev": {left: base[4], right: select[4]},
            "dev_input_sha256": digest(blob), "holdout_input_sha256": digest(holdout),
            "original_test_sha256": source_sha, "selector_sha256": retrieval["selector_sha256"],
            "repair_sha256": retrieval["repair_sha256"],
            "protocol": "paired comparison under fixed retrieval and prompt; report both arms on new document",
        }
        with (root / "frozen_config.json").open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=("dev", "holdout"))
    parser.add_argument("--original-test", required=True, type=Path)
    args = parser.parse_args()
    analyze(args.root, args.split, args.original_test)
