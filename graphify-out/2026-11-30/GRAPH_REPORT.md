# Graph Report - LegalRAG  (2026-11-30)

## Corpus Check
- 639 files · ~516,834 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 124 file(s) not represented in the graph (top: .jsonl 114, .ipynb 3, (none) 2)

## Summary
- 1496 nodes · 3151 edges · 134 communities (65 shown, 69 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 205 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6fca88c4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_evaluation.py
- LegalStructureParser
- patches.py
- classifier.py
- config.py
- parse_legal_structure
- cleaner.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- retrieval/__init__.py
- registry.py
- base.yml
- _parser_chunk
- chunk.py
- coverage.py
- build.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- legal_aware.py
- audit_pdf
- compute_cer.py
- DenseIndex
- retrieval/__init__.py
- postprocess_lines
- make_chunk
- PaddleEngine
- build_colab_embeddings.py
- documents
- FixedSizeChunker
- corpus/__init__.py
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
- retrieval.py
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
- re
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- test_pipeline.py
- LegalLabelTesseractEngine
- json
- DocumentMeta
- LineClassifier
- cnn
- legal-rag
- VLLM
- apply_page_patches
- measure_chunk_tokens.py
- OperationDetector
- test_ocr.py
- .parse_output
- EasyOcrEngine
- legal_rag/pipeline.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- map.py
- evaluate.py
- ClauseChunker
- ParserState
- ocr_labels.py
- render_page
- audit.py
- test_word.py
- TestLaborCode2019Benchmarks
- qa.py
- word.py
- ParagraphChunker
- validate_chunks
- check_page_quality
- TestChunkIdMetadataInvariant
- compare_paddle.py
- test_chunking.py
- ValidationReport

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 54 edges
2. `LegalAwareChunker` - 37 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `BM25Index` - 24 edges
7. `resolve_document()` - 24 edges
8. `extract_pdf_lines()` - 24 edges
9. `DenseIndex` - 23 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_legal_engine_uses_recovery_and_separate_cache()` --calls--> `_config_params()`  [INFERRED]
  tests/unit/test_ocr_labels.py → src/legal_rag/corpus/ocr.py
- `test_is_relevant_clause_level()` --uses--> `RelevantRef`  [INFERRED]
  tests/unit/test_evaluation.py → src/legal_rag/qa/schema.py
- `run_vietocr_on_images()` --uses--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `_audit()` --uses--> `PdfAudit`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/audit.py
- `test_invalid_date_rejected()` --uses--> `RegistryError`  [INFERRED]
  tests/unit/test_registry.py → src/legal_rag/corpus/registry.py

## Import Cycles
- None detected.

## Communities (134 total, 69 thin omitted)

### Community 0 - "test_evaluation.py"
Cohesion: 0.17
Nodes (19): parse_record(), QASchemaError, _chunk(), DummyRetriever, _record(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+11 more)

### Community 2 - "patches.py"
Cohesion: 0.18
Nodes (7): _apply_one(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), PatchError, _stripped_blob(), normalize_vi()

### Community 3 - "classifier.py"
Cohesion: 0.08
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.11
Nodes (7): clean_line(), strip_heading_noise(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "cleaner.py"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 9 - "BM25Index"
Cohesion: 0.10
Nodes (8): bm25(), dense(), hybrid(), BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.15
Nodes (8): lines(), pdf(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), is_page_number()

### Community 12 - "registry.py"
Cohesion: 0.14
Nodes (6): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_registry_loads_all_documents(), test_select_filters_by_id()

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 16 - "coverage.py"
Cohesion: 0.24
Nodes (8): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), normalize_article()

### Community 17 - "build.py"
Cohesion: 0.19
Nodes (6): _resolve_ocr_pages(), run_corpus_build(), _sha256(), ocr_document(), _one(), OcrEngine

### Community 18 - "retrieve.py"
Cohesion: 0.10
Nodes (8): main(), bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.19
Nodes (11): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page() (+3 more)

### Community 20 - ".chunk"
Cohesion: 0.15
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 22 - "legal_aware.py"
Cohesion: 0.13
Nodes (3): BaseChunker, join_text(), make_chunk()

### Community 23 - "audit_pdf"
Cohesion: 0.18
Nodes (11): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+3 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.13
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - "DenseIndex"
Cohesion: 0.11
Nodes (6): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index(), DenseIndex

### Community 26 - "retrieval/__init__.py"
Cohesion: 0.13
Nodes (5): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 28 - "make_chunk"
Cohesion: 0.32
Nodes (3): join_text(), LegalStructureParser, make_chunk()

### Community 30 - "build_colab_embeddings.py"
Cohesion: 0.24
Nodes (3): load_chunks(), main(), sha256_file()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 35 - "test_build.py"
Cohesion: 0.11
Nodes (21): build_document(), DocumentBuildResult, _make_chunker(), validate_chunk_id_invariant(), _audit(), _document(), _lines(), _pdf_with_empty_page() (+13 more)

### Community 36 - "ArticleChunker"
Cohesion: 0.19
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

### Community 45 - "retrieval.py"
Cohesion: 0.11
Nodes (19): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+11 more)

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

### Community 58 - "re"
Cohesion: 0.27
Nodes (8): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, ValidationIssue

### Community 61 - "build_gold_retrieval.py"
Cohesion: 0.24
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

### Community 68 - "LegalLabelTesseractEngine"
Cohesion: 0.13
Nodes (8): get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrUnavailable, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency(), test_get_engine_unknown()

### Community 69 - "json"
Cohesion: 0.35
Nodes (7): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of()

### Community 70 - "DocumentMeta"
Cohesion: 0.16
Nodes (7): DocumentMeta, resolve_document(), test_invalid_date_rejected(), test_invalid_status_rejected(), test_metadata_fields_are_copied(), test_resolve_accepts_document_meta(), test_resolve_unknown_id_is_neutral()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "apply_page_patches"
Cohesion: 0.42
Nodes (6): apply_page_patches(), _line(), test_bad_anchor_raises(), test_missing_page_raises(), test_page86_patch_matches_ocr_evidence(), test_replace_page_between_anchors()

### Community 79 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 84 - "legal_rag/pipeline.py"
Cohesion: 0.18
Nodes (6): save_corpus(), load_patches(), _git_commit(), run_pipeline(), _sha256(), test_load_patches_directory_filters_document()

### Community 111 - "map.py"
Cohesion: 0.30
Nodes (8): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping()

### Community 112 - "evaluate.py"
Cohesion: 0.16
Nodes (6): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), pipeline()

### Community 115 - "ocr_labels.py"
Cohesion: 0.16
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 117 - "audit.py"
Cohesion: 0.18
Nodes (7): audit(), build(), build_docx(), audit_registry(), main(), PdfAudit, write_audit_report()

### Community 122 - "word.py"
Cohesion: 0.38
Nodes (4): _git_commit(), build_word(), chunk_paragraphs(), _extract()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 617 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **69 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `test_build.py`, `ArticleChunker`, `.chunk_from_pdf`, `classifier.py`, `LegalAwareChunker`, `parse_legal_structure`, `_parser_chunk`, `extractor.py`, `registry.py`, `ClauseChunker`, `build.py`, `legal_aware.py`, `audit_pdf`, `test_word.py`, `word.py`, `make_chunk`, `ParagraphChunker`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07682926829268293 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `TestChunkIdMetadataInvariant`, `test_build.py`, `.chunk_from_pdf`, `DocumentMeta`, `_parser_chunk`, `chunk.py`, `build.py`, `.chunk`, `legal_rag/pipeline.py`, `legal_aware.py`, `word.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `LegalAwareChunker` (e.g. with `IdentityResolver` and `StructureRegistry`) actually correct?**
  _`LegalAwareChunker` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10695187165775401 - nodes in this community are weakly interconnected._