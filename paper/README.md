> **Latest research:** [Controlled v3 summary](../docs/research/controlled_v3_results.md) and [experiment code](../experiments/controlled_v3/README.md). The paper package below is the historical revision; do not mix its results with controlled v3.

# Beyond Hit@k — Reproducible Paper Package

This directory contains the IEEEtran LaTeX manuscript (`main.tex`), verified bibliography (`references.bib`), literature matrix (`literature_matrix.md`), and auto-generated tables (`generated/tables/*.tex`) and figures (`figures/*.pdf|png`).

## Regenerating Tables and Figures (No Manual Edits)

After running Phase 1 (CPU), and optionally Phase 2 (Colab T4 GPU) and Human Evaluation:

```powershell
# Phase 1 only (unexecuted GPU & human eval cells emit TBD)
.\.venv\Scripts\python.exe scripts\build_paper_assets.py `
  --cpu-dir output\paper_experiments\paper_cpu_20261222_v1

# Full update after Colab T4 ZIP and blinded human evaluation are ready
.\.venv\Scripts\python.exe scripts\build_paper_assets.py `
  --cpu-dir output\paper_experiments\paper_cpu_20261222_v1 `
  --gpu-dir output\paper_experiments\paper_gpu_results_v1 `
  --human-eval output\paper_experiments\human_eval_scored.json
```

## Compiling the PDF

Requires MiKTeX / TeX Live with `IEEEtran`, `booktabs`, `graphicx`, `hyperref`, `amsmath`, `xcolor`, `multirow`, `cite`:

```powershell
cd paper
latexmk -pdf -interaction=nonstopmode main.tex
```

## Disclaimer

This research system is **for research purposes only** and **does not replace professional legal advice**.
