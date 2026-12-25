"""Offline contract checks for the frozen research package (no model calls)."""
import hashlib
import json
from pathlib import Path
import unittest

from paper_controlled_runner import SUITE
from paper_v2_metrics import evaluate, holm, strict_match
from paper_a100_generation import budget_batches
from paper_v2_generation import MAX_NEW_TOKENS


class ControlledExperimentContracts(unittest.TestCase):
    def test_original_sources_match_lock(self):
        root = Path(__file__).parent
        lock = json.loads((root / "lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["suite"], SUITE)
        for name, expected in lock["code_sha256"].items():
            self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(), expected)
        self.assertEqual(
            hashlib.sha256((root / "paper_a100_generation.py").read_bytes()).hexdigest(),
            "52336548268fa53330e299556b98e882872775179cafd5e962cbce3bc83e43a9",
        )

    def test_same_article_number_in_wrong_document_not_a_hit(self):
        ref = {"document_id": "law_a", "article": "5", "clause": "2"}
        self.assertFalse(strict_match(ref, {"document_id": "law_b", "article": "5", "clause": "2"}))
        self.assertFalse(strict_match(ref, {"document_id": "law_a", "article": "5", "clause": "1"}))
        self.assertTrue(strict_match(ref, {"document_id": "law_a", "article": "Điều 5", "clause": "2"}))

    def test_aggregated_chunk_does_not_mix_metadata(self):
        ref = {"document_id": "law_a", "article": "5", "clause": "2"}
        self.assertFalse(strict_match(ref, {"source_refs": [
            {"document_id": "law_a", "article": "5", "clause": "1"},
            {"document_id": "law_b", "article": "5", "clause": "2"},
        ]}))

    def test_hit_and_rank_contract(self):
        ref = {"document_id": "law_a", "article": "5"}
        gold = [{"id": "q", "relevant": [ref]}]
        rows = {
            "wrong": {"document_id": "law_b", "article": "5"},
            "right": {"document_id": "law_a", "article": "5"},
        }
        result = evaluate(gold, {"q": ["wrong", "right"]}, rows)
        self.assertEqual(result["hit_at_k"]["1"]["hits"], 0)
        self.assertEqual(result["hit_at_k"]["5"]["hits"], 1)
        self.assertEqual(result["mrr_at_10"], 0.5)
        with self.assertRaises(ValueError):
            evaluate(gold, {"q": ["right", "right"]}, rows)

    def test_holm_is_monotone_and_bounded(self):
        corrected = holm({"a": 0.01, "b": 0.04, "c": 0.50})
        self.assertAlmostEqual(corrected["a"], 0.03)
        self.assertAlmostEqual(corrected["b"], 0.08)
        self.assertAlmostEqual(corrected["c"], 0.50)

    def test_a100_batch_size_and_padding_budget(self):
        items = [
            {"plan": {"input_tokens": n}, "record": {"query_id": str(i)}}
            for i, n in enumerate([1000, 300, 500, 350, 900])
        ]
        budget = 2 * (MAX_NEW_TOKENS + 1000)
        groups = list(budget_batches(items, limit=2, budget=budget))
        self.assertEqual(sum(map(len, groups)), len(items))
        for group in groups:
            self.assertLessEqual(len(group), 2)
            self.assertLessEqual((max(x["plan"]["input_tokens"] for x in group) + MAX_NEW_TOKENS)
                                 * len(group), budget)


if __name__ == "__main__":
    unittest.main()
