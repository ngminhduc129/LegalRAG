"""Prompt construction, context formatting, and citation grounding checks."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from legal_rag.qa.schema import normalize_article, normalize_clause

DEFAULT_SYSTEM_PROMPT = (
    "Bạn là trợ lý pháp lý về Pháp luật Lao động Việt Nam. "
    "Chỉ trả lời dựa trên ngữ cảnh được cung cấp. "
    "Mọi khẳng định pháp lý phải trích dẫn đúng Điều/Khoản/Điểm có trong ngữ cảnh "
    "theo dạng [Điều X, Khoản Y] hoặc [Điều X]. "
    "Tuyệt đối không tự suy diễn hoặc trích dẫn điều luật ngoài ngữ cảnh. "
    "Nếu ngữ cảnh có điều khoản ghi chú hết hiệu lực hoặc sửa đổi/bổ sung, "
    "phải cảnh báo rõ ràng cho người dùng. "
    "Nếu ngữ cảnh không đủ thông tin để trả lời, hãy nêu rõ là không đủ căn cứ trong tài liệu được cung cấp."
)

_EXPIRED_STATUS_VALUES = {"expired", "repealed", "het_hieu_luc", "hết hiệu lực"}
_CITATION_PATTERN = re.compile(
    r"(?:Khoản\s+(?P<clause>\d+[a-zA-ZđĐ]?)\s+)?Điều\s+(?P<article>\d+[a-zA-ZđĐ]?)",
    flags=re.IGNORECASE,
)


def _is_expired(chunk: Dict[str, Any]) -> bool:
    for key in ("status", "effective_status", "validity"):
        val = str(chunk.get(key) or "").strip().lower()
        if val in _EXPIRED_STATUS_VALUES:
            return True
    return bool(chunk.get("is_expired") is True)


def format_context(chunks: Sequence[Dict[str, Any]]) -> str:
    """Format retrieved chunks into numbered legal context blocks with provenance."""
    blocks: List[str] = []
    for idx, chunk in enumerate(chunks, 1):
        doc_id = chunk.get("document_id") or "unknown"
        article = chunk.get("article")
        clause = chunk.get("clause")
        point = chunk.get("point")
        title = chunk.get("article_title")

        header_parts = [f"[{idx}] Văn bản: {doc_id}"]
        if article:
            art_label = str(article)
            if not art_label.lower().startswith("điều"):
                art_label = f"Điều {art_label}"
            header_parts.append(art_label)
        if clause:
            header_parts.append(f"Khoản {clause}")
        if point:
            header_parts.append(f"Điểm {point}")
        if title:
            header_parts.append(f"({title})")
        if _is_expired(chunk):
            header_parts.append("[CẢNH BÁO: HẾT HIỆU LỰC]")

        header = " | ".join(header_parts)
        content = str(chunk.get("content") or "").strip()
        blocks.append(f"{header}\n{content}")
    return "\n\n".join(blocks)


def build_messages(
    question: str,
    chunks: Sequence[Dict[str, Any]],
    system_prompt: Optional[str] = None,
) -> List[Dict[str, str]]:
    """Build chat messages for instruction-tuned LLMs."""
    context = format_context(chunks)
    user_content = (
        f"Ngữ cảnh pháp lý:\n{context}\n\n"
        f"Câu hỏi: {question.strip()}\n\n"
        "Trả lời (tiếng Việt, kèm trích dẫn [Điều ..., Khoản ...]):"
    )
    return [
        {"role": "system", "content": system_prompt or DEFAULT_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def extract_citations(text: str) -> List[Tuple[str, Optional[str]]]:
    """Extract unique (article, clause) pairs cited in generated text."""
    seen: set[Tuple[str, Optional[str]]] = set()
    citations: List[Tuple[str, Optional[str]]] = []
    for match in _CITATION_PATTERN.finditer(text or ""):
        article = normalize_article(match.group("article"))
        raw_clause = match.group("clause")
        clause = normalize_clause(raw_clause) if raw_clause else None
        key = (article, clause)
        if article and key not in seen:
            seen.add(key)
            citations.append(key)
    return citations


def check_citation_grounding(
    answer: str, chunks: Sequence[Dict[str, Any]]
) -> Dict[str, Any]:
    """Verify whether every article/clause cited in the answer exists in chunks."""
    cited = extract_citations(answer)
    ctx_articles = {
        normalize_article(c.get("article"))
        for c in chunks
        if c.get("article") is not None
    }
    ctx_article_clauses = {
        (normalize_article(c.get("article")), normalize_clause(c.get("clause")))
        for c in chunks
        if c.get("article") is not None and c.get("clause") is not None
    }

    grounded: List[Dict[str, Optional[str]]] = []
    ungrounded: List[Dict[str, Optional[str]]] = []
    for article, clause in cited:
        is_ok = (
            (article, clause) in ctx_article_clauses
            if clause is not None
            else article in ctx_articles
        )
        entry = {"article": article, "clause": clause}
        if is_ok:
            grounded.append(entry)
        else:
            ungrounded.append(entry)

    total = len(cited)
    return {
        "total_citations": total,
        "grounded_citations": grounded,
        "ungrounded_citations": ungrounded,
        "grounding_rate": round(len(grounded) / total, 4) if total else 1.0,
    }
