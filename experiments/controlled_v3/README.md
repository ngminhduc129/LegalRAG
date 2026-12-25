# Controlled v3: frozen research audit

This directory preserves the exact source bytes executed for the controlled v3 paper. The four core scripts are pinned by `lock.json`; `paper_a100_generation.py` is the separately validated optimized generation variant.

| File | Purpose |
|---|---|
| `paper_controlled_runner.py` | Validate input hashes, run the four stages and manage run identity. |
| `paper_v2_metrics.py` | Strict gold-metadata matching, paired statistics, hint variants and Holm correction. |
| `paper_v2_retrieval.py` | Seven chunking strategies × four retrievers × two metadata conditions, and matched reranking pools. |
| `paper_v2_generation.py` | Six Qwen2.5-7B generation arms and automatic evidence verification. |
| `paper_a100_generation.py` | Separate batched greedy generation run on A100. |

## Requirements

Use the [Colab notebook](../../notebooks/colab_paper_experiments_controlled_v3.ipynb) and its pinned dependencies. The full input archive is not in this commit. Obtain the authorized original archive `paper_gpu_bundle_controlled_v3.zip` and verify SHA-256:

```text
0b9499862c8c7fd0e146a8d3e78a826b51809f04603a1475d0b6692bd240a877
```

Extract it into a separate inputs directory. The bundle includes the same four core scripts and `lock.json`; the runner verifies the exact corpus, question, chunking and code hashes before executing. Do not substitute an earlier archive, regenerate the frozen benchmark or modify its input files.

## Run in stages

From the repository root, with the input bundle extracted into `/path/to/inputs`:

```bash
python experiments/controlled_v3/paper_controlled_runner.py --inputs /path/to/inputs --out output/paper_experiments/v3_smoke --stage audit --smoke
python experiments/controlled_v3/paper_controlled_runner.py --inputs /path/to/inputs --out output/paper_experiments/v3_full --stage audit
python experiments/controlled_v3/paper_controlled_runner.py --inputs /path/to/inputs --out output/paper_experiments/v3_full --stage retrieval
python experiments/controlled_v3/paper_controlled_runner.py --inputs /path/to/inputs --out output/paper_experiments/v3_full --stage rerank
```

The GPU stages require a CUDA GPU. To run the original generation stage, add `--stage generation` with the same full-run directory. The paper's actual complete generation results used a **separate A100 run**, reusing completed full retrieval/reranking results byte for byte:

```bash
python experiments/controlled_v3/paper_a100_generation.py --inputs /path/to/inputs --source output/paper_experiments/v3_full --out output/paper_experiments/v3_a100
```

The optimizer refuses non-A100 GPUs and an incomplete/smoke source run. Keep original generation checkpoints separate. Its source SHA-256 is `52336548268fa53330e299556b98e882872775179cafd5e962cbce3bc83e43a9`.

## Evaluation scope

The 300 questions are a historical regression set, not a genuinely independent held-out test. Four standardized hint conditions share the same gold labels. Generation uses original question wording. The verifier checks supplied sources, quotations and NLI entailment; this is automated support, not human-validated legal answer accuracy. No Oracle RAG or new independent question set was used.

See the [research results summary](../../docs/research/controlled_v3_results.md).
