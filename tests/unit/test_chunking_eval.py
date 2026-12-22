"""Unit tests for fair multi-article/clause matching across chunking strategies."""

from legal_rag.evaluation.retrieval import evaluate_retrieval, is_relevant
from legal_rag.qa.schema import RelevantRef, parse_record


def _multi_article_chunk():
    return {
        "chunk_id": "labor_code_2019_fixed_500_3",
        "document_id": "labor_code_2019",
        "article": None,
        "clause": None,
        "articles": ["Điều 35", "Điều 36"],
        "clauses": ["1", "2"],
        "content": "span across two articles",
        "source_refs": [
            {
                "document_id": "labor_code_2019",
                "article": "Điều 35",
                "clause": "1",
                "source_chunk_id": "labor_code_2019_điều_35_1_a_point",
            },
            {
                "document_id": "labor_code_2019",
                "article": "Điều 36",
                "clause": "2",
                "source_chunk_id": "labor_code_2019_điều_36_2_none_clause",
            },
        ],
    }


def test_source_refs_match_multi_article_chunk_at_article_and_clause_levels():
    chunk = _multi_article_chunk()
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "35", "1")], "article")
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "36", "2")], "article")
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "35", "1")], "clause")
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "36", "2")], "clause")
    # Must NOT cross-pair article 35 with clause 2
    assert not is_relevant(chunk, [RelevantRef("labor_code_2019", "35", "2")], "clause")
    assert not is_relevant(chunk, [RelevantRef("labor_code_2019", "37")], "article")
    assert not is_relevant(chunk, [RelevantRef("nd_12_2022", "35", "1")], "article")


def test_article_chunk_matches_contained_clause_via_source_refs():
    chunk = {
        "chunk_id": "labor_code_2019_article_112",
        "document_id": "labor_code_2019",
        "article": "Điều 113",
        "clause": None,
        "content": "full article",
        "source_refs": [
            {"document_id": "labor_code_2019", "article": "Điều 113", "clause": "1"},
            {"document_id": "labor_code_2019", "article": "Điều 113", "clause": "2"},
        ],
    }
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "113", "2")], "clause")
    assert not is_relevant(chunk, [RelevantRef("labor_code_2019", "113", "9")], "clause")


def test_legal_aware_article_intro_does_not_match_specific_clause():
    chunk = {
        "chunk_id": "labor_code_2019_điều_113_none_none_article_intro",
        "document_id": "labor_code_2019",
        "article": "Điều 113",
        "clause": None,
        "content": "intro only",
    }
    assert is_relevant(chunk, [RelevantRef("labor_code_2019", "113", "1")], "article")
    assert not is_relevant(chunk, [RelevantRef("labor_code_2019", "113", "1")], "clause")


def test_evidence_chunk_id_matches_wrapped_source_chunk_id():
    chunk = {
        "chunk_id": "tt_19_2021_fixed_500_2",
        "document_id": "tt_19_2021",
        "article": None,
        "clause": None,
        "source_refs": [
            {
                "document_id": "tt_19_2021",
                "article": "Điều 5",
                "clause": "3",
                "source_chunk_id": "tt_19_2021_điều_5_3_none_clause__occ4",
            }
        ],
    }
    ref = RelevantRef(
        document_id="tt_19_2021",
        article="3",
        evidence_chunk_ids=("tt_19_2021_điều_5_3_none_clause__occ4",),
    )
    assert is_relevant(chunk, [ref], "article")
    assert is_relevant(chunk, [ref], "clause")
    other = RelevantRef(
        document_id="tt_19_2021",
        article="3",
        evidence_chunk_ids=("tt_19_2021_điều_5_3_none_clause__occ999",),
    )
    assert not is_relevant(chunk, [other], "article")


def test_evaluate_retrieval_with_multi_article_chunk():
    record = parse_record(
        {
            "id": "q_multi",
            "question": "Quyền đơn phương chấm dứt hợp đồng?",
            "relevant": [{"document_id": "labor_code_2019", "article": "35", "clause": "1"}],
        },
        1,
    )

    class StaticRetriever:
        def search(self, query, k=10):
            c = _multi_article_chunk()
            return [(c["chunk_id"], 1.0, c)]

    res = evaluate_retrieval([record], StaticRetriever(), k_values=[1, 5], level="clause")
    assert res["metrics"]["hit_rate_at_k"]["1"] == 1.0
    assert res["metrics"]["mrr"] == 1.0
