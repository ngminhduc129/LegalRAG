# Graph Report - LegalRAG  (2026-11-26)

## Corpus Check
- 634 files · ~514,638 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 124 file(s) not represented in the graph (top: .jsonl 114, .ipynb 3, (none) 2)

## Summary
- 1451 nodes · 3034 edges · 110 communities (56 shown, 54 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 197 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d25b60a6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- json
- LegalStructureParser
- patches.py
- classifier.py
- config.py
- parse_legal_structure
- re
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- retrieval/__init__.py
- registry.py
- base.yml
- cleaner.py
- chunk.py
- DenseIndex
- pathlib
- retrieve.py
- ocr.py
- .chunk
- Metrics
- ClauseChunker
- audit_pdf
- compute_cer.py
- pathlib
- rrf_fusion
- Any
- build.py
- PaddleEngine
- build_colab_embeddings.py
- documents
- FixedSizeChunker
- typer
- BaseRetriever
- test_build.py
- ArticleChunker
- base.yaml
- retrieval
- default.yaml
- retrieval
- generate.py
- llm
- TestDenseIndex
- variants
- build_dense_index
- baselines
- baselines
- corpus
- dense
- evaluation
- hybrid
- legal_aware.yaml
- corpus
- dense
- evaluation
- hybrid
- evaluation.yaml
- .chunk_from_pdf
- evaluation.py
- audit
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- _safe_id_part
- TesseractEngine
- json
- corpus/__init__.py
- test_pipeline.py
- cnn
- legal-rag
- VLLM
- TestChunkIdMetadataInvariant
- measure_chunk_tokens.py
- check_page_quality
- TestLaborCode2019Benchmarks
- .parse_output
- EasyOcrEngine
- kilo.json
- vllm_serving.sh
- LLM_benchmark

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 49 edges
2. `LegalAwareChunker` - 35 edges
3. `LegalStructureParser` - 35 edges
4. `build_document()` - 26 edges
5. `extract_pdf_lines()` - 24 edges
6. `parse_legal_structure()` - 24 edges
7. `BM25Index` - 24 edges
8. `DenseIndex` - 23 edges
9. `FixedSizeChunker` - 22 edges
10. `resolve_document()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `main()` --uses--> `DenseIndex`  [INFERRED]
  scripts/build_colab_embeddings.py → src/legal_rag/retrieval/dense.py
- `test_build_fails_on_chunk_id_invariant_violation()` --uses--> `LegalAwareChunker`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/chunking/legal_aware.py
- `TestChunkIdMetadataInvariant` --uses--> `LegalAwareChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `TestLegalAwareChunker` --uses--> `LegalAwareChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `FixedSizeChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py

## Import Cycles
- None detected.

## Communities (110 total, 54 thin omitted)

### Community 0 - "json"
Cohesion: 0.06
Nodes (51): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+43 more)

### Community 1 - "LegalStructureParser"
Cohesion: 0.07
Nodes (8): is_article_intro_start(), LineClassifier, LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState, TestClassifier

### Community 2 - "patches.py"
Cohesion: 0.13
Nodes (14): _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches(), PatchError, _stripped_blob() (+6 more)

### Community 3 - "classifier.py"
Cohesion: 0.08
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.10
Nodes (8): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "re"
Cohesion: 0.10
Nodes (12): OperationDetector, _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator (+4 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.09
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.13
Nodes (6): BM25Retriever, BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.11
Nodes (12): lines(), pdf(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus() (+4 more)

### Community 12 - "registry.py"
Cohesion: 0.09
Nodes (14): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected() (+6 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "cleaner.py"
Cohesion: 0.11
Nodes (10): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+2 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 16 - "DenseIndex"
Cohesion: 0.15
Nodes (4): DenseRetriever, HybridEvaluatorRetriever, DenseIndex, HybridRetriever

### Community 17 - "pathlib"
Cohesion: 0.13
Nodes (3): main(), pipeline(), map_gold()

### Community 18 - "retrieve.py"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr.py"
Cohesion: 0.05
Nodes (29): _apply_pkg_resources_shim(), _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages() (+21 more)

### Community 20 - ".chunk"
Cohesion: 0.14
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "audit_pdf"
Cohesion: 0.13
Nodes (15): audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit, PdfAudit, write_audit_report(), _blank_pdf() (+7 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.14
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - "pathlib"
Cohesion: 0.23
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "rrf_fusion"
Cohesion: 0.16
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 28 - "build.py"
Cohesion: 0.14
Nodes (12): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), validate_chunk_id_invariant(), get_engine() (+4 more)

### Community 30 - "build_colab_embeddings.py"
Cohesion: 0.17
Nodes (5): load_chunks(), main(), sha256_file(), _git_commit(), main()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 33 - "typer"
Cohesion: 0.20
Nodes (6): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), _git_commit()

### Community 35 - "test_build.py"
Cohesion: 0.14
Nodes (16): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_ocr_required(), test_build_document_ok() (+8 more)

### Community 36 - "ArticleChunker"
Cohesion: 0.21
Nodes (5): _aggregate_source_metadata(), ArticleChunker, finish_clause(), _source_reference(), TestArticleChunker

### Community 37 - "base.yaml"
Cohesion: 0.20
Nodes (9): generation, citation_format, llm, prompt, max_tokens, model, temperature, system (+1 more)

### Community 38 - "retrieval"
Cohesion: 0.20
Nodes (10): b, enabled, k1, tokenizer, enabled, model, top_k, retrieval (+2 more)

### Community 39 - "default.yaml"
Cohesion: 0.20
Nodes (9): generation, citation_format, llm, prompt, max_tokens, model, temperature, system (+1 more)

### Community 40 - "retrieval"
Cohesion: 0.20
Nodes (10): b, enabled, k1, tokenizer, enabled, model, top_k, retrieval (+2 more)

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "build_dense_index"
Cohesion: 0.19
Nodes (4): bm25(), dense(), hybrid(), build_dense_index()

### Community 46 - "baselines"
Cohesion: 0.29
Nodes (7): article, clause, fixed_size, paragraph, baselines, chunk_size, overlap

### Community 47 - "baselines"
Cohesion: 0.29
Nodes (7): article, clause, fixed_size, paragraph, baselines, chunk_size, overlap

### Community 48 - "corpus"
Cohesion: 0.33
Nodes (6): corpus, document_id, document_name, document_number, expected_articles, pdf_path

### Community 49 - "dense"
Cohesion: 0.33
Nodes (6): batch_size, device, enabled, max_length, model, dense

### Community 50 - "evaluation"
Cohesion: 0.33
Nodes (6): evaluation, dev_set_path, generation_metrics, metrics, retrieval_k, test_set_path

### Community 51 - "hybrid"
Cohesion: 0.33
Nodes (6): enabled, fusion_method, rrf_k, weight_bm25, weight_dense, hybrid

### Community 52 - "legal_aware.yaml"
Cohesion: 0.33
Nodes (5): chunk_types, document_id, enabled, output_dir, preserve_hierarchy

### Community 53 - "corpus"
Cohesion: 0.33
Nodes (6): corpus, document_id, document_name, document_number, expected_articles, pdf_path

### Community 54 - "dense"
Cohesion: 0.33
Nodes (6): batch_size, device, enabled, max_length, model, dense

### Community 55 - "evaluation"
Cohesion: 0.33
Nodes (6): evaluation, dev_set_path, generation_metrics, metrics, retrieval_k, test_set_path

### Community 56 - "hybrid"
Cohesion: 0.33
Nodes (6): enabled, fusion_method, rrf_k, weight_bm25, weight_dense, hybrid

### Community 57 - "evaluation.yaml"
Cohesion: 0.33
Nodes (5): dev_set_path, generation_metrics, metrics, retrieval_k, test_set_path

### Community 61 - "build_gold_retrieval.py"
Cohesion: 0.22
Nodes (7): load_chunks(), main(), emit(), emit_cross(), make_question(), normalize_article(), snippet_of()

### Community 62 - "legal_aware"
Cohesion: 0.40
Nodes (5): chunking, legal_aware, chunk_types, enabled, preserve_hierarchy

### Community 63 - "experiment"
Cohesion: 0.40
Nodes (5): experiment, log_level, output_dir, run_id, seed

### Community 64 - "legal_aware"
Cohesion: 0.40
Nodes (5): chunking, legal_aware, chunk_types, enabled, preserve_hierarchy

### Community 65 - "experiment"
Cohesion: 0.40
Nodes (5): experiment, log_level, output_dir, run_id, seed

### Community 69 - "json"
Cohesion: 0.35
Nodes (7): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 79 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 600 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **54 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `registry.py` to `FixedSizeChunker`, `LegalStructureParser`, `classifier.py`, `ArticleChunker`, `parse_legal_structure`, `test_build.py`, `LegalAwareChunker`, `_parser_chunk`, `extractor.py`, `cleaner.py`, `.chunk`, `ClauseChunker`, `audit_pdf`, `Any`, `build.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 28 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.05767543859649123 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `test_build.py`, `re`, `_parser_chunk`, `extractor.py`, `registry.py`, `cleaner.py`, `chunk.py`, `TestChunkIdMetadataInvariant`, `.chunk`, `.chunk_from_pdf`, `Any`, `build.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `LegalStructureParser` be split into smaller, more focused modules?**
  _Cohesion score 0.06874717322478517 - nodes in this community are weakly interconnected._
- **Why does `DenseIndex` connect `DenseIndex` to `json`, `BM25Index`, `retrieval/__init__.py`, `TestDenseIndex`, `build_dense_index`, `retrieve.py`, `pathlib`, `build_colab_embeddings.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._