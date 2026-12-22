"""Unit tests for paper asset generation and human evaluation scoring scripts."""

import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from score_human_eval import cohen_kappa, score_round1, score_round2


def test_cohen_kappa_perfect_and_weighted():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    assert cohen_kappa(["1", "2", "3", "4"], ["1", "2", "3", "5"], weights="quadratic") is not None
    assert cohen_kappa([], []) is None


def test_score_round1_handles_blank_cells_as_incomplete():
    rows_a = [{"query_id": "q1", "context_sufficiency": ""}, {"query_id": "q2", "context_sufficiency": ""}]
    rows_b = [{"query_id": "q1", "context_sufficiency": ""}, {"query_id": "q2", "context_sufficiency": ""}]
    res = score_round1(rows_a, rows_b)
    assert res["status"] == "incomplete"
    assert res["paired_rated"] == 0


def test_score_round2_computes_hallucination_and_citation_rates():
    rows_a = [{
        "query_id": "q1",
        "answer_correctness_1_5": "4",
        "completeness_1_5": "5",
        "clarity_1_5": "4",
        "total_legal_claims": "4",
        "unsupported_legal_claims": "1",
        "citations_correct": "3",
        "citations_partial": "1",
        "citations_incorrect": "0",
        "primary_error_code": "ER07",
    }]
    rows_b = [{
        "query_id": "q1",
        "answer_correctness_1_5": "5",
        "completeness_1_5": "4",
        "clarity_1_5": "4",
        "total_legal_claims": "4",
        "unsupported_legal_claims": "0",
        "citations_correct": "4",
        "citations_partial": "0",
        "citations_incorrect": "0",
        "primary_error_code": "",
    }]
    res = score_round2(rows_a, rows_b)
    assert res["hallucination"]["annotator_a"]["hallucination_rate"] == 0.25
    assert res["citations"]["annotator_a"]["accuracy"] == 0.75
    assert res["error_codes"]["annotator_a"] == {"ER07": 1}


def test_provenance_manifest_integrity_if_generated():
    prov_path = REPO_ROOT / "paper/generated/provenance.json"
    if not prov_path.exists():
        return
    prov = json.loads(prov_path.read_text(encoding="utf-8"))
    assert len(prov["tables"]) >= 10
    assert len(prov["figures"]) >= 10  # PDF + PNG pairs
    for k, info in prov["sources"].items():
        assert (REPO_ROOT / info["path"]).exists(), f"Missing source for {k}: {info['path']}"
        assert len(info["sha256"]) == 64
