"""Unit tests for prompt formatting and citation grounding checks."""

from legal_rag.generation.prompt import (
    build_messages,
    check_citation_grounding,
    extract_citations,
    format_context,
)


def _chunk(article="113", clause="1", content="Người lao động được nghỉ hằng năm.", **extra):
    return {
        "chunk_id": f"labor_code_2019_{article}_{clause}",
        "document_id": "labor_code_2019",
        "article": article,
        "clause": clause,
        "content": content,
        **extra,
    }


def test_format_context_includes_provenance_and_expired_warning():
    text = format_context([_chunk(status="het_hieu_luc")])
    assert "labor_code_2019" in text
    assert "Điều 113" in text
    assert "Khoản 1" in text
    assert "CẢNH BÁO: HẾT HIỆU LỰC" in text


def test_build_messages_has_system_and_user_roles():
    msgs = build_messages("Nghỉ phép năm bao nhiêu ngày?", [_chunk()])
    assert len(msgs) == 2
    assert msgs[0]["role"] == "system"
    assert msgs[1]["role"] == "user"
    assert "Điều 113" in msgs[1]["content"]


def test_extract_citations_parses_article_and_clause():
    cites = extract_citations("Theo Khoản 1 Điều 113 và Điều 35 Bộ luật Lao động.")
    assert ("113", "1") in cites
    assert ("35", None) in cites


def test_check_citation_grounding_flags_ungrounded_articles():
    chunks = [_chunk(article="113", clause="1")]
    answer = "Theo [Khoản 1 Điều 113] và [Điều 999], người lao động được nghỉ."
    report = check_citation_grounding(answer, chunks)
    assert report["total_citations"] == 2
    assert report["grounded_citations"] == [{"article": "113", "clause": "1"}]
    assert report["ungrounded_citations"] == [{"article": "999", "clause": None}]
    assert report["grounding_rate"] == 0.5
