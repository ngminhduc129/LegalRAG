"""Prepare paired BGE-M3 inputs for a selective clause-intro study."""

import argparse
import gzip
import hashlib
import json
import pickle
import re
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path

from legal_rag.retrieval.chunks import fingerprint

MATCH_FIELDS = ("document_id", "article", "clause", "structure_role", "operation_id")
PROMPT_FIELDS = (
    "document_id", "document_name", "document_number", "article", "article_title",
    "clause", "point", "page_start", "page_end", "status", "effective_from",
    "effective_to", "content",
)
PENALTY = re.compile(r"phạt tiền.{0,100}?\d[\d., ]*\s*đồng\b", re.I)
MONEY = re.compile(r"\d[\d., ]*\s*(?:(?:triệu|nghìn|ngàn)\s+)?đồng\b", re.I)
SUBJECT = (
    r"người (?:sử dụng lao động|lao động|sử dụng|có thẩm quyền|khiếu nại|tố cáo)"
    r"|cơ quan(?: bảo hiểm xã hội)?|tổ chức|cá nhân|doanh nghiệp"
    r"|ủy ban nhân dân|chủ tịch|bộ trưởng|giám đốc|thanh tra|thủ trưởng"
    r"|bảo hiểm xã hội(?: việt nam)?|người đứng đầu"
)
LEADING_SUBJECT = re.compile(rf"^(?:{SUBJECT})\b", re.I)
SUBJECT_FRAME = re.compile(
    rf"^(?:{SUBJECT})\b[^:]*?\b(?:có trách nhiệm|có thẩm quyền|có quyền|phải|thực hiện|giải quyết|xác định)\b"
    rf"|^(?:đối với|phạt cảnh cáo đối với|phạt tiền[^:]*?đối với)\s+(?:{SUBJECT})\b",
    re.I,
)
DEPENDENT_POINT = re.compile(
    r"^(?:không|có|đã|được|phải|chỉ|buộc|giữ|thực hiện|cung cấp|gửi|nộp|báo cáo|"
    r"thông báo|tiếp nhận|xác định|giải quyết|phối hợp|chịu|trả|đóng|sử dụng|"
    r"vi phạm|tính|lập|cấp|thu|kiểm tra|quyết định|chủ trì)\b", re.I,
)
CONDITION = re.compile(
    r"\b(?:trường hợp|trừ khi|trừ trường hợp|nếu|chỉ khi|khi(?! có một trong)|trong thời hạn|"
    r"trong vòng|kể từ|với điều kiện|áp dụng đối với)\s+[^:]{8,}", re.I,
)
NESTED_BOUNDARY = re.compile(r"(?:^|\n)\s*[_.,…„]*(?:\d+[.,)]|[a-zđ¡]\))\s+", re.I)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def nfc(text):
    return unicodedata.normalize("NFC", text)


def compact(text):
    return " ".join(nfc(text).split())


def passage(chunk):
    hierarchy = [chunk.get(field) for field in ("chapter", "section", "article", "article_title")]
    if chunk.get("clause"):
        hierarchy.append(f"Khoản {chunk['clause']}")
    if chunk.get("point"):
        hierarchy.append(f"Điểm {chunk['point']}")
    return nfc(" ".join(part for part in (*hierarchy, chunk["content"]) if part))


def apply_repair(chunks, spec):
    """Apply source-scoped changes only when the expected snapshot still matches."""
    by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    if len(by_id) != len(chunks):
        raise ValueError("Source chunk IDs are not unique")
    instances = {(c["document_id"], c.get("structure_instance_id")) for c in chunks}
    changed = {}
    for edit in spec["updates"]:
        chunk = by_id[edit["chunk_id"]]
        if sha(chunk["content"].encode("utf-8")) != edit["content_sha256"]:
            raise ValueError(f"Repair anchor changed: {edit['chunk_id']}")
        if any(chunk.get(field) != value for field, value in edit["expected"].items()):
            raise ValueError(f"Repair metadata changed: {edit['chunk_id']}")
        changed[edit["chunk_id"]] = dict(chunk, **edit["set"])
    addition = spec["addition"]
    template = by_id[addition["template_chunk_id"]]
    added = dict(template, **addition["set"])
    if (added["document_id"], added["structure_instance_id"]) in instances:
        raise ValueError("New clause instance is already used")
    repaired = [
        dict(changed.get(chunk["chunk_id"], chunk), **spec["status_overrides"].get(chunk["document_id"], {}))
        for chunk in chunks
    ]
    repaired.append(dict(added, **spec["status_overrides"].get(added["document_id"], {})))
    corrected = {c["chunk_id"]: c for c in repaired}
    if len(corrected) != len(repaired):
        raise ValueError("Repair introduced duplicate chunk IDs")
    for edit in changed.values():
        if edit["parent_id"] == added["chunk_id"] and valid_parent(edit, corrected) is None:
            raise ValueError(f"Invalid repaired parent for {edit['chunk_id']}")
    return repaired, [c["chunk_id"] for c in (*changed.values(), added)]


def valid_parent(point, chunks):
    if point.get("chunk_type") != "point" or not point.get("point") or not point.get("clause"):
        return None
    parent = chunks.get(point.get("parent_id"))
    if not parent or parent.get("chunk_type") != "clause_intro" or not parent.get("retrieval_eligible", True):
        return None
    if parent.get("point") or any(parent.get(field) != point.get(field) for field in MATCH_FIELDS):
        return None
    if not parent.get("structure_instance_id") or point.get("parent_instance_id") != parent["structure_instance_id"]:
        return None
    if not (0 < parent["page_start"] <= parent["page_end"] <= point["page_start"] <= point["page_end"]):
        return None
    text = nfc(parent["content"].strip())
    if not text or NESTED_BOUNDARY.search(text) or NESTED_BOUNDARY.search(point["content"]):
        return None
    if compact(text).casefold() in compact(point["content"]).casefold():
        return None
    return parent


def missing_context(point, parent):
    """Identify cues that the intro supplies and the point itself does not state."""
    body = compact(point).lower()
    intro = compact(parent).lower()
    reasons = []
    if (PENALTY.search(intro) and not (PENALTY.search(body) or MONEY.search(body))
            and re.search(r"\b(?:hành vi|vi phạm)\b", intro)):
        reasons.append("fine")
    if SUBJECT_FRAME.search(intro) and DEPENDENT_POINT.search(body) and not LEADING_SUBJECT.search(body):
        reasons.append("subject")
    if CONDITION.search(intro) and not CONDITION.search(body):
        reasons.append("condition")
    return reasons


def collect_new_chunks(pdf, spec):
    # Initialize parsing before importing the corpus extractor.
    from legal_rag import parsing  # noqa: F401
    from legal_rag.chunking.legal_aware import LegalAwareChunker
    from legal_rag.corpus.extractor import parse_corpus
    from legal_rag.corpus.registry import DocumentMeta

    if sha(pdf.read_bytes()) != spec["pdf_sha256"]:
        raise ValueError(f"New source differs from the verified PDF: {pdf}")
    meta = DocumentMeta(pdf=pdf, **spec["registry"])
    parsed = parse_corpus(pdf, meta)
    chunks = LegalAwareChunker(meta).chunk(parsed.chunks)
    return [dict(c, retrieval_eligible=c.get("retrieval_eligible", True)) for c in chunks]


def rank(queries, vectors, model):
    import numpy as np

    queries = [{"query_id": row["query_id"], "question": row["question"]} for row in queries]
    embedded = model.encode(
        [nfc(row["question"]) for row in queries], batch_size=16,
        normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=True,
    )
    keys = list(vectors)
    scores = embedded @ np.stack(list(vectors.values())).T
    top = np.argsort(-scores, axis=1, kind="stable")[:, :5]
    return [
        dict(row, chunk_ids=[keys[i] for i in indices])
        for row, indices in zip(queries, top, strict=True)
    ]


def prepare(args):
    import torch
    from sentence_transformers import SentenceTransformer

    spec = json.loads(args.repair.read_text(encoding="utf-8"))
    for field, path in (
        ("corpus", args.corpus), ("index", args.index), ("source", args.source),
        ("original_test", args.original_test),
    ):
        if sha(path.read_bytes()) != spec["input_sha256"][field]:
            raise ValueError(f"Input checksum differs: {path}")
    with args.index.open("rb") as stream:
        index = pickle.load(stream)
    chunks = read_jsonl(args.corpus)
    old_eligible = [c for c in chunks if c.get("retrieval_eligible", True)]
    if fingerprint(old_eligible) != spec["eligible_fingerprint"]:
        raise ValueError("Retrieval eligibility changed")
    repaired, changed_ids = apply_repair(chunks, spec)
    if args.split == "holdout":
        new_chunks = collect_new_chunks(args.holdout_pdf, spec["holdout"])
        if {c["document_id"] for c in new_chunks} & {c["document_id"] for c in repaired}:
            raise ValueError("Holdout document was already in the tuning corpus")
        repaired += new_chunks
        changed_ids.extend(c["chunk_id"] for c in new_chunks if c["retrieval_eligible"])
    eligible = {c["chunk_id"]: c for c in repaired if c.get("retrieval_eligible", True)}
    if len(eligible) != sum(c.get("retrieval_eligible", True) for c in repaired):
        raise ValueError("Non-unique eligible IDs after repair")
    saved = dict(zip(index["doc_ids"], index["embeddings"], strict=True))
    changed = set(changed_ids)
    vectors = {chunk_id: saved[chunk_id] for chunk_id in eligible if chunk_id not in changed}
    if args.model.name != index["model_revision"]:
        raise ValueError("Use the original BGE-M3 model revision")
    torch.set_num_threads(args.threads)
    model = SentenceTransformer(str(args.model), device="cpu", local_files_only=True)
    model.max_seq_length = index["max_length"]
    texts = [passage(eligible[chunk_id]) for chunk_id in changed_ids]
    token_counts = {key: len(model.tokenizer.encode(text, add_special_tokens=True))
                    for key, text in zip(changed_ids, texts, strict=True)}
    new_vectors = model.encode(
        texts, batch_size=16, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=True,
    )
    vectors.update(zip(changed_ids, new_vectors, strict=True))
    vectors = {chunk_id: vectors[chunk_id] for chunk_id in eligible}
    questions = [
        {"query_id": row["id"], "question": row["question"]}
        for row in read_jsonl(args.questions)
    ]
    if len({row["query_id"] for row in questions}) != len(questions):
        raise ValueError("Duplicate question IDs")
    if any(re.search(r"\b(?:điều|khoản|điểm)\s+\d+", row["question"], re.I) for row in questions):
        raise ValueError("A question gives away an article, clause, or point number")
    rows = rank(questions, vectors, model)
    selected = {key: eligible[key] for row in rows for key in row["chunk_ids"]}
    sibling_counts = Counter(
        (chunk["parent_id"], chunk["point"]) for chunk in eligible.values()
        if chunk.get("parent_id") and chunk.get("point") and chunk.get("chunk_type") == "point"
    )
    ambiguous_parents = {key for (key, _), count in sibling_counts.items() if count > 1}
    all_candidates = {}
    active = {}
    for key, point in selected.items():
        if point.get("parent_id") in ambiguous_parents:
            continue
        parent = valid_parent(point, eligible)
        if parent:
            reasons = missing_context(point["content"], parent["content"])
            all_candidates[key] = {"clause_intro_chunk_id": parent["chunk_id"], "reasons": reasons}
            if reasons:
                active[key] = {k: parent[k] for k in ("chunk_id", "content", "page_start", "page_end")}
                active[key]["reasons"] = reasons
    question_bytes = args.questions.read_bytes()
    if args.split == "dev" and sha(question_bytes) != spec["input_sha256"]["dev"]:
        raise ValueError("The dev question set has changed")
    retrieval = {
        "model": index["model_name"], "revision": index["model_revision"],
        "max_length": model.max_seq_length, "device": "cpu", "top_k": 5,
        "candidate_chunks": len(eligible), "eligible_fingerprint": fingerprint(list(eligible.values())),
        "index_sha256": spec["input_sha256"]["index"], "qa_sha256": sha(question_bytes),
        "repair_sha256": sha(args.repair.read_bytes()), "selector_sha256": sha(Path(__file__).read_bytes()),
        "source_sha256": spec["input_sha256"]["source"],
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "passage_prefix": "", "query_prefix": "", "similarity": "normalized cosine", "unicode": "NFC",
    }
    plan = {
        "rows": {args.split: rows},
        "chunks": {key: {f: chunk.get(f) for f in PROMPT_FIELDS} for key, chunk in selected.items()},
        "retrieval": {args.split: retrieval}, "clause_parents": active,
    }
    blob = json.dumps(plan, ensure_ascii=False, sort_keys=True).encode("utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    name = f"{args.out.name}_{args.split}"
    with (args.out / f"{name}_inputs.json.gz").open("xb") as stream:
        stream.write(gzip.compress(blob, mtime=0))
    with (args.out / f"{args.split}_corpus.jsonl").open("x", encoding="utf-8") as stream:
        for chunk in repaired:
            print(json.dumps(chunk, ensure_ascii=False), file=stream)
    write_json(args.out / f"{args.split}_retrieval_audit.json", {
        "retrieval": retrieval, "bundle_sha256": sha(blob), "rows": rows,
        "repairs_and_new_chunk_token_counts": token_counts,
        "eligible_intro_by_point": all_candidates,
        "ambiguous_parent_ids": sorted(ambiguous_parents),
        "changed_questions": sum(any(key in active for key in row["chunk_ids"]) for row in rows),
        "linked_sources": sum(key in active for row in rows for key in row["chunk_ids"]),
        "reasons_per_unique_intro": dict(Counter(r for p in active.values() for r in p["reasons"])),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("repair", "corpus", "index", "source", "original-test", "questions", "model", "out"):
        parser.add_argument(f"--{path}", type=Path, required=True)
    parser.add_argument("--split", choices=("dev", "holdout"), required=True)
    parser.add_argument("--holdout-pdf", type=Path)
    parser.add_argument("--threads", type=int, default=4)
    prepare(parser.parse_args())
