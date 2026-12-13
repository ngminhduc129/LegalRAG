"""Point-only context, evidence audit and rendering from the frozen DOCX runner."""

import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone


def messages(question, chunks, prompt):
    sources = []
    for number, chunk in enumerate(chunks, 1):
        fields = [f"S{number}", f"document_id={chunk['document_id']}", chunk["document_name"] or "",
                  chunk["document_number"] or "", chunk["article"] or "", chunk["article_title"] or ""]
        if chunk.get("clause"):
            fields.append(f"Khoản {chunk['clause']}")
        if chunk.get("point"):
            fields.append(f"Điểm {chunk['point']}")
        status = chunk.get("status", "unknown")
        if status == "repealed":
            status = f"hết hiệu lực, chỉ dùng cho trường hợp lịch sử; ngày cuối còn hiệu lực: {chunk['effective_to']}"
        elif chunk.get("effective_from"):
            status = f"{status}; bắt đầu có hiệu lực: {chunk['effective_from']}"
        fields.append(f"Hiệu lực: {status}")
        sources.append(" | ".join(fields) + "\n" + chunk["content"])
    context = "\n\n".join(sources)
    return [{"role": "system", "content": prompt},
            {"role": "user", "content": f"Câu hỏi: {question}\n\nNguồn tham chiếu:\n{context}"}]


def normalized(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def public_source(chunk):
    today = datetime.now(timezone(timedelta(hours=7))).date().isoformat()
    keys = ("chunk_id", "document_id", "document_name", "document_number", "article", "article_title",
            "clause", "point", "page_start", "page_end", "word_start", "word_end",
            "status", "effective_from", "effective_to")
    result = {key: chunk.get(key) for key in keys}
    status = chunk.get("status")
    if status in {"repealed", "expired"} or (chunk.get("effective_to") or today) < today:
        validity = "Hết hiệu lực"
    elif (chunk.get("effective_from") or today) > today:
        validity = "Chưa có hiệu lực"
    else:
        validity = {"current": "Còn hiệu lực", "amended": "Đã sửa đổi"}.get(status, "Chưa xác minh")
    return dict(result, validity=validity)


def audit_claim(claim, chunks):
    keys = ("text", "source", "document_id", "quote")
    if not isinstance(claim, dict) or not all(isinstance(claim.get(k), str) and claim[k].strip() for k in keys):
        return {"status": "invalid_claim"}
    source = claim["source"].strip()
    allowed = {f"S{i}": chunk for i, chunk in enumerate(chunks, 1)}
    result = dict(text=claim["text"], source=source, cited_document_id=claim["document_id"], quote=claim["quote"])
    if source not in allowed:
        return dict(result, status="source_outside_context")
    chunk = allowed[source]
    result.update(chunk_id=chunk["chunk_id"], location=public_source(chunk))
    quote = normalized(claim["quote"])
    if claim["document_id"].strip() != chunk["document_id"]:
        status = "wrong_document"
    elif len(quote.split()) < 6 or quote not in normalized(chunk["content"]):
        status = "quote_unverified"
    else:
        status = "awaiting_nli"
    return dict(result, status=status)


def screen(raw, chunks, classify, threshold, *, include_clause_intro=False):
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip(), flags=re.I)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        value = None
    claims = value.get("claims") if isinstance(value, dict) else None
    audit = []
    if isinstance(claims, list):
        outcome = "answered" if claims else "abstained"
        audit = [audit_claim(claim, chunks) for claim in claims]
    else:
        outcome = "invalid_json"
    pending = [row for row in audit if row["status"] == "awaiting_nli"]
    if pending:
        premises = pending
        if include_clause_intro:
            sources = {chunk["chunk_id"]: (f"S{i}", chunk) for i, chunk in enumerate(chunks, 1)}
            premises = []
            for row in pending:
                _, point = sources[row["chunk_id"]]
                parent = sources.get(point.get("parent_id"))
                if (point.get("chunk_type") == "point" and parent
                        and parent[1].get("chunk_type") == "clause_intro"
                        and parent[1]["document_id"] == point["document_id"]):
                    source, intro = parent
                    row["clause_intro"] = dict(source=source, location=public_source(intro), quote=intro["content"])
                    premises.append(dict(row, quote=intro["content"] + "\n" + row["quote"]))
                else:
                    premises.append(row)
        for row, scores in zip(pending, classify(premises), strict=True):
            label = max(scores, key=scores.get)
            status = "needs_review"
            if scores[label] >= threshold:
                status = {"entailment": "automated_support", "contradiction": "automated_contradiction"}.get(label, status)
            row.update(status=status, nli=scores)
    supported = [row for row in audit if row["status"] == "automated_support"]
    lines = []
    for row in supported:
        loc = row["location"]
        ref = [loc["document_name"] or loc["document_id"], loc["article"]]
        if loc["clause"]:
            ref.append(f"Khoản {loc['clause']}")
        if loc["point"]:
            ref.append(f"Điểm {loc['point']}")
        if loc["status"] == "repealed":
            ref.append("văn bản đã hết hiệu lực; chỉ là căn cứ lịch sử")
        lines.append(row["text"].rstrip(".") + " [" + ", ".join(x for x in ref if x) + "].")
    if lines:
        answer = "\n".join(lines) + "\nCần đối chiếu thời điểm áp dụng nếu dùng kết quả để xử lý một vụ việc cụ thể."
    else:
        answer = "Chưa đủ căn cứ trong các đoạn được truy xuất để trả lời."
    status = "answered" if supported else ("invalid_json" if outcome == "invalid_json" else "insufficient_evidence")
    return {"status": status, "outcome": outcome, "answer": answer, "claims": supported}, audit
