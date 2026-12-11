import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

def write_json(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")

def has_support(row):
    return any(claim["status"] == "automated_support" for claim in row["claims"])

def aggregate(predictions, audits, metrics):
    outcomes = Counter(row["outcome"] for row in predictions)
    claims = [claim for row in predictions for claim in row["claims"]]
    statuses = Counter(claim["status"] for row in audits for claim in row["claims"])
    assert dict(outcomes) == metrics["output_counts"]
    assert dict(statuses) == metrics["claim_status"]
    assert len(claims) == metrics["claim_count"]
    assert sum(map(has_support, audits)) == metrics["with_supported_claim"]
    codes = [str(claim.get("source", "")).strip() if isinstance(claim, dict) else "" for claim in claims]
    return {
        "query_count": len(predictions),
        "outcomes": dict(outcomes),
        "parsed_claims": len(claims),
        "single_retrieved_source": sum(bool(re.fullmatch(r"S[1-5]", code)) for code in codes),
        "multiple_source_codes": sum(len(re.findall(r"S[1-5](?![0-9])", code)) > 1 for code in codes),
        "correct_canonical_document": metrics["correct_document"],
        "literal_quote": metrics["verified_quotes"],
        "automated_support": statuses["automated_support"],
        "automated_contradiction": statuses["automated_contradiction"],
        "needs_review": statuses["needs_review"],
        "wrong_document_id": statuses["wrong_document"],
        "source_outside_context": statuses["source_outside_context"],
        "unsupported_or_unverified_claims": len(claims) - statuses["automated_support"],
        "questions_with_supported_claim": metrics["with_supported_claim"],
        "source_status_unknown": sum(
            claim.get("source_status") == "unknown" for row in audits for claim in row["claims"]
        ),
    }

parser = argparse.ArgumentParser()
parser.add_argument("split", choices=["dev", "test"])
parser.add_argument("sha256")
parser.add_argument("size", type=int)
args = parser.parse_args()
split = args.split
run = Path(__file__).resolve().parent
plan = read_json(run / "evaluation_plan.json")
base = run.parent / plan["baseline_run_id"]
archive = run / f'{plan["run_id"]}_{split}.zip'
assert archive.stat().st_size == args.size and sha(archive.read_bytes()) == args.sha256
expected = {
    "config.json", f"metrics_{split}.json", f"{split}_predictions.jsonl",
    f"{split}_citation_audit.jsonl", "run.log"
}
if split == "test":
    expected.update({"frozen_config.json", "metrics_dev.json", "dev_predictions.jsonl", "dev_citation_audit.jsonl"})
target = run / split
with ZipFile(archive) as zipped:
    assert set(zipped.namelist()) == expected and len(zipped.namelist()) == len(expected)
    assert zipped.testzip() is None
    target.mkdir(exist_ok=True)
    for name in zipped.namelist():
        data = zipped.read(name)
        destination = target / name
        if destination.exists():
            assert destination.read_bytes() == data
        else:
            with destination.open("xb") as stream:
                stream.write(data)

old_config = read_json(base / "config.json")
new_config = read_json(target / "config.json")
assert old_config["prompt"] != new_config["prompt"]
assert (run / "prompt.txt").read_text(encoding="utf-8").strip() == new_config["prompt"].strip()
assert sha((run / "prompt.txt").read_bytes()) == plan["prompt_sha256"]
assert {k: v for k, v in old_config.items() if k not in {"run_id", "prompt"}} == {
    k: v for k, v in new_config.items() if k not in {"run_id", "prompt"}
}
if split == "test":
    for name in ("config.json", "metrics_dev.json", "dev_predictions.jsonl", "dev_citation_audit.jsonl"):
        assert (run / "dev" / name).read_bytes() == (target / name).read_bytes()
    assert (run / "frozen_config.json").read_bytes() == (target / "frozen_config.json").read_bytes()
    frozen = read_json(target / "frozen_config.json")
    assert frozen["config_sha256"] == sha((target / "config.json").read_bytes())
    assert frozen["dev_metrics_sha256"] == sha((target / "metrics_dev.json").read_bytes())
    assert frozen["test_qa_sha256"] == plan["splits"]["test"]["qa_sha256"]

packed = gzip.decompress((run / "inputs.json.gz").read_bytes())
assert sha(packed) == plan["input_sha256"]
assert packed == gzip.decompress((base / "inputs.json.gz").read_bytes())
inputs = json.loads(packed)
original_qa = Path("data/qa/gold_retrieval.jsonl") if split == "test" else Path("data/qa/dev_no_article_numbers_20261203.jsonl")
assert sha(original_qa.read_bytes()) == plan["splits"][split]["qa_sha256"] == new_config["retrieval"][split]["qa_sha256"]
qa = {row["id"]: row for row in read_rows(original_qa) if row["split"] == split}
packed_rows = inputs["rows"][split]
old_pred = read_rows(base / f"{split}_predictions.jsonl")
new_pred = read_rows(target / f"{split}_predictions.jsonl")
old_audit = read_rows(base / f"{split}_citation_audit.jsonl")
new_audit = read_rows(target / f"{split}_citation_audit.jsonl")
assert len(qa) == len(packed_rows) == len(old_pred) == len(new_pred) == len(old_audit) == len(new_audit) == plan["splits"][split]["queries"]
for source, old, new, prev_audit, curr_audit in zip(packed_rows, old_pred, new_pred, old_audit, new_audit):
    for field in ("query_id", "question", "chunk_ids"):
        assert source[field] == old[field] == new[field]
    assert source["question"] == qa[source["query_id"]]["question"]
    assert len(source["chunk_ids"]) == 5
    assert source["query_id"] == prev_audit["query_id"] == curr_audit["query_id"]

report = {
    "split": split,
    "baseline_run_id": plan["baseline_run_id"],
    "revised_run_id": plan["run_id"],
    "archive_sha256": args.sha256,
    "same_question_ids_text_and_ranked_retrieved_chunks": True,
    "same_config_except_run_id_and_prompt": True,
    "baseline": aggregate(old_pred, old_audit, read_json(base / "metrics.json")["splits"][split]),
    "revised": aggregate(new_pred, new_audit, read_json(target / f"metrics_{split}.json")["splits"][split]),
    "paired_questions": {
        "gained_support": [new["query_id"] for old, new in zip(old_audit, new_audit) if not has_support(old) and has_support(new)],
        "lost_support": [new["query_id"] for old, new in zip(old_audit, new_audit) if has_support(old) and not has_support(new)],
    },
}
path = target / "comparison.json"
if not path.exists():
    write_json(path, report)
else:
    assert read_json(path) == report
positions = {row["query_id"]: i for i, row in enumerate(packed_rows)}
sample = []
for query_id in plan["splits"][split]["manual_sample_query_ids"]:
    i = positions[query_id]
    row = packed_rows[i]
    sample.append({
        "query_id": query_id,
        "question": row["question"],
        "reference_metadata": qa[query_id]["relevant"],
        "retrieved": {f"S{n}": inputs["chunks"][key] for n, key in enumerate(row["chunk_ids"], 1)},
        "baseline_prediction": old_pred[i],
        "revised_prediction": new_pred[i],
        "baseline_audit": old_audit[i],
        "revised_audit": new_audit[i],
    })
path = target / "paired_review_sample.json"
if not path.exists():
    write_json(path, sample)
else:
    assert read_json(path) == sample
print(json.dumps({**report, "paired_questions": {k: len(v) for k, v in report["paired_questions"].items()}}, ensure_ascii=False, indent=2))
