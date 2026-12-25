# Repository layout and artifact retention

The project is separated into four clear workflows:

| Area | Canonical location | Policy |
|---|---|---|
| Application | `src/legal_rag/`, `configs/`, `deploy/` | Keep API and pipeline paths stable. |
| Tooling | `scripts/`, `notebooks/`, `tests/` | Maintain runnable entry points and regression tests. |
| Research experiments | `experiments/controlled_v3/` | Version the configuration, exact source code and input hashes. |
| Research summary and paper | `docs/research/controlled_v3_results.md`, `paper/` | Keep the historical public manuscript and a current research summary separate. |
| Documentation | `docs/`, `reports/` | Keep earlier architecture and audit material available. |
| Source and runtime data | `data/`, `output/`, `out/`, `gold_preprocess/` | Preserve existing tracked evidence; new generated caches should remain local. |

## Retention

The repository already contains many historical data, run artifacts and Graphify cache files. This restructuring deliberately leaves all previously tracked files intact. Ignore rules prevent additional generated outputs from being accidentally staged; they do not untrack existing files or remove historical results. Do not delete or rewrite historical runs or source corpus files without explicit review.

Keep new large indexes, embeddings, raw generation predictions, temporary diagnostics and experiment ZIPs outside new commits. Use a named run directory and preserve hashes, configurations and aggregate summaries. Never commit .env files, API keys or personal data. Do not publish external evaluation questions without confirming the source permissions.

The public v3 research summary contains aggregate metrics only. The revised draft, private frozen input and full result archives are kept separately. The v3 code is a distinct experiment; the older scripts and paper remain unchanged, and the new documentation points readers to the correct protocol.
