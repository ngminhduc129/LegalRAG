# Controlled v3 research results

This is a short summary of the completed frozen experiment, not a new independent evaluation. The exact runnable source is under [experiments/controlled_v3](../../experiments/controlled_v3/README.md).

## Scope and completion

- 300 historically exposed test questions; five exact development/test duplicates identified.
- 56 retrieval conditions (7 chunking methods × 2 metadata conditions × 4 retrievers).
- Four matched hint variants over the original questions; 40 paired statistical contrasts.
- 9 matched-pool reranking conditions; pools of 20, 50, and 100.
- 6 generation arms with all 1,800 records completed. The final generation used A100 with length-bucketed batches and a fixed prompt budget. T4 retrieval/reranking results were retained separately and reused without mixing old partial generation outputs.
- No Oracle RAG or expert human answer evaluation.

## Key results

Original-query, legal-aware, metadata-enabled strict retrieval:

| Configuration | Hit@1 | Hit@5 |
|---|---:|---:|
| BM25 | 282/300 | 289/300 |
| MiniLM | 198/300 | 243/300 |
| BGE-M3 | 261/300 | 280/300 |
| Hybrid RRF | 272/300 | 290/300 |
| Hybrid RRF + reranker, pool 50 | 283/300 | 293/300 |

A strict hit requires correct annotated instrument/article and clause when specified, not just a matching article number. Hit@5 is not legal answer accuracy or all-reference recall.

Across the 300 original questions, the RRF + reranker generation arm had at least one automatically supported claim in 148/300 (49.3%); 145 of the 293 strict retrieval hits had such support. The measured gap is a motivation for further evaluation, not proof that the remaining answers are necessarily incorrect. No human adjudication was performed. The 300 questions should not be treated as evidence of generalization.

## Provenance

- Protocol: `legalrag-controlled-v3`; completed variant: `controlled_v3_a100_batch_v1`.
- Frozen input corpus SHA-256: `48c38adc9184fc453820553b69e12fb010c23733632f31e14356c46f275af4e6`.
- Frozen gold QA SHA-256: `858f2ccd8b5441a6a1cee3d2f6b4359492c97a65083994fb211e6b888b51ec90`.
- Optimized generation source SHA-256: `52336548268fa53330e299556b98e882872775179cafd5e962cbce3bc83e43a9`.

The underlying full input/archive and revised manuscript are maintained separately. Do not substitute older paper tables or infer that a fresh clone alone reproduces the full GPU experiment.
