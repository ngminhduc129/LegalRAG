# LegalRAG

Vietnamese labor-law Retrieval-Augmented Generation (RAG), built as a research prototype and reproducible empirical evaluation project.

The pipeline retains document, article, clause and point identities from the source legislation. It combines lexical and dense retrieval, Reciprocal Rank Fusion (RRF), cross-encoder reranking and evidence-aware answer generation.

## Latest research: Beyond Hit@k (controlled v3)

**[Research protocol and results summary](docs/research/controlled_v3_results.md)** · [Reproduction guide](experiments/controlled_v3/README.md) · [Colab notebook](notebooks/colab_paper_experiments_controlled_v3.ipynb)

The frozen regression benchmark includes 300 historically exposed questions, 56 retrieval settings, 9 matched-pool reranking settings and 1,800 generation records across six configurations.

| Retriever/configuration | Strict Hit@5 |
|---|---:|
| BM25 | 96.3% (289/300) |
| MiniLM | 81.0% (243/300) |
| BGE-M3 | 93.3% (280/300) |
| Hybrid RRF | 96.7% (290/300) |
| Hybrid RRF + reranker (pool 50) | 97.7% (293/300) |

Original-query, metadata-enabled legal-aware configuration. These are **retrieval** results, not answer accuracy. At 97.7% strict Hit@5, the reranked RAG arm had at least one automatically supported claim in 49.3% of all questions. No independent held-out generalization or human legal-answer-accuracy claim is made.

## Project structure

```text
LegalRAG/
├── src/legal_rag/              # Core library
│   ├── parsing/                # Structure-aware legal parsing
│   ├── chunking/               # Seven chunking strategies
│   ├── corpus/                 # DOCX/PDF ingestion and validation
│   ├── retrieval/              # BM25, dense, fusion and reranking
│   ├── generation/             # Answer generation and citation verification
│   ├── evaluation/             # Metrics and coverage checks
│   ├── qa/                     # Evaluation dataset utilities
│   ├── serving/                # HTTP service and interface
│   └── cli/                    # Command-line entry points
├── configs/                    # Corpus and pipeline configurations
├── scripts/                    # Pipeline and tooling entry points
├── notebooks/                  # Colab workflows
├── experiments/controlled_v3/  # Frozen research runner and protocol lock
├── paper/                      # Historical paper package
├── docs/                       # Architecture, usage and research guides
├── tests/                      # Automated tests
├── data/                       # Source corpus, versions and derived indexes
└── output/                     # Historical run results; avoid adding new caches
```

[Repository layout and retention policy](docs/repository_layout.md) · [Architecture](docs/architecture/ARCHITECTURE.md) · [Data flow](docs/data_flow.md) · [Serving](docs/serving.md) · [QA schema](docs/qa_schema.md)

## Clone and run

Python 3.10+ is required. GPU-dependent dense retrieval and generation additionally need the appropriate GPU runtime and model downloads. The original Word ingestion pipeline requires Microsoft Word on Windows; the included built corpus can be used without Word.

```bash
git clone https://github.com/ngminhduc129/LegalRAG.git
cd LegalRAG
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
legal-rag --help
```

Run a lexical query with an explicitly selected corpus and a fresh index path:

```bash
legal-rag retrieve bm25 "nghỉ phép năm bao nhiêu ngày" --chunks data/chunks/docx_legal_v1/all_legal_aware.jsonl --index data/indexes/bm25/local_demo_index.pkl --top-k 5
```

Run focused offline tests:

```bash
python -m pytest tests/unit
python -m unittest discover -s experiments/controlled_v3 -p "test_*.py"
```

For the historical HTTP demo, see [serving instructions](docs/serving.md) and `compose.yaml`. Its matched corpus/index assets and Nemotron/OpenRouter configuration are separate from the Qwen controlled-v3 experiment.

For the full historical pipeline (including DOCX/PDF/OCR, indexing, serving, and evaluation commands), see the [extended pipeline guide](docs/pipeline_guide_legacy.md). For the latest controlled experiment, follow the [v3 protocol](experiments/controlled_v3/README.md) instead.

## Research artifacts

- [Controlled v3 protocol and code](experiments/controlled_v3/) — includes the exact locked runner, metrics, retrieval, generation, and the A100 batching variant.
- [Controlled v3 results summary](docs/research/controlled_v3_results.md) — current measured outcomes and limitations.
- [Earlier research paper](paper/README.md) — retained as historical evidence, not merged into v3 results.

The v3 locked input bundle, complete per-query result archive and revised manuscript are not distributed in this commit. The research summary and code are available; a full rerun requires the original input bundle with matching SHA-256. Do not substitute older data or combine runs.

## Technology

Python, BM25 (Underthesea), multilingual MiniLM, BGE-M3, RRF, cross-encoder reranking, Qwen2.5-7B-Instruct, mDeBERTa NLI, Hugging Face Transformers, Sentence Transformers, FastAPI, and Google Colab.

## Disclaimer

Research and educational use only. This system does not replace professional legal advice. Automatic grounding measurements do not establish legal correctness, completeness or current legal validity.
