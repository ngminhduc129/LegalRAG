# Graph Report - LegalRAG  (2026-12-08)

## Corpus Check
- 685 files · ~604,877 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 186 file(s) not represented in the graph (top: .jsonl 162, .pkl 5, .pptx 5)

## Summary
- 1760 nodes · 3797 edges · 141 communities (77 shown, 64 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 259 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a8758584`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- cleaner.py
- DenseIndex
- test_serving.py
- classifier.py
- config.py
- parse_legal_structure
- chunking/__init__.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- api
- prompt.py
- ocr_labels.py
- base.yml
- compare_substitute_dev.py
- json
- evaluate.py
- audit.py
- dense
- ocr_page
- corpus/build.py
- Metrics
- BaseChunker
- compare_dev_hybrid.py
- compute_cer.py
- bm25.py
- audit.py
- extractor.py
- LegalStructureParser
- PaddleEngine
- test_evaluation.py
- documents
- api.py
- Any
- BaseRetriever
- test_build.py
- FixedSizeChunker
- base.yaml
- retrieval
- default.yaml
- retrieval
- json
- llm
- TestDenseIndex
- variants
- generate.py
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
- runtime.py
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- retrieval.py
- LineClassifier
- word.py
- measure_chunk_tokens.py
- DocumentMeta
- cnn
- legal-rag
- VLLM
- DenseIndex
- pytest
- ClauseChunker
- test_ocr.py
- .parse_output
- ParserState
- plot_substitute_dev.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- Any
- legal_rag/pipeline.py
- map_gold_to_chunks
- legal_aware.py
- retrieve.py
- retrieval/__init__.py
- test_word.py
- TestLaborCode2019Benchmarks
- save_csv
- ._find_signature_index
- chunk.py
- coverage.py
- _safe_id_part
- TestPageQuality
- run_pipeline
- LegalLabelTesseractEngine
- map_gold
- TestChunkIdMetadataInvariant
- corpus/__init__.py
- OcrUnavailable

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 56 edges
2. `LegalAwareChunker` - 38 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `BM25Index` - 24 edges
7. `resolve_document()` - 24 edges
8. `extract_pdf_lines()` - 23 edges
9. `DenseIndex` - 22 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_allocate_largest_remainder()` --calls--> `allocate()`  [INFERRED]
  tests/unit/test_compare_substitute.py → scripts/compare_substitute_dev.py
- `test_allocate_never_exceeds_population()` --calls--> `allocate()`  [INFERRED]
  tests/unit/test_compare_substitute.py → scripts/compare_substitute_dev.py
- `test_aggregate_macro_skips_undefined_pairs()` --calls--> `aggregate()`  [INFERRED]
  tests/unit/test_compare_substitute.py → scripts/compare_substitute_dev.py
- `main()` --calls--> `Qwen`  [INFERRED]
  scripts/compare_substitute_dev.py → src/legal_rag/serving/api.py
- `main()` --calls--> `messages()`  [INFERRED]
  scripts/compare_substitute_dev.py → src/legal_rag/serving/grounding.py

## Import Cycles
- None detected.

## Communities (141 total, 64 thin omitted)

### Community 0 - "cleaner.py"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 1 - "DenseIndex"
Cohesion: 0.11
Nodes (6): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), test_indexes_and_evaluator_select_the_same_corpus(), TestHybridFusion

### Community 2 - "test_serving.py"
Cohesion: 0.15
Nodes (10): Qwen, test_recover_label(), chunk(), test_artifact_integrity(), test_locked_profile(), test_messages_match_frozen_runner(), test_qwen_defaults(), test_qwen_model_override() (+2 more)

### Community 3 - "classifier.py"
Cohesion: 0.10
Nodes (18): clean_line(), extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount() (+10 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.13
Nodes (5): parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "chunking/__init__.py"
Cohesion: 0.06
Nodes (15): IdentityResolver, OperationDetector, StructureRecord, StructureRegistry, _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title() (+7 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.16
Nodes (4): BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "api"
Cohesion: 0.05
Nodes (46): build, environment, healthcheck, image, ports, volumes, create_host_path, HF_HUB_OFFLINE (+38 more)

### Community 11 - "prompt.py"
Cohesion: 0.11
Nodes (15): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+7 more)

### Community 12 - "ocr_labels.py"
Cohesion: 0.19
Nodes (9): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+1 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "compare_substitute_dev.py"
Cohesion: 0.11
Nodes (21): aggregate(), allocate(), citation_scores(), git_commit(), main(), percentile(), preflight(), render_report() (+13 more)

### Community 15 - "json"
Cohesion: 0.16
Nodes (10): build(), digest(), load(), rows(), compare(), read(), rows(), write() (+2 more)

### Community 16 - "evaluate.py"
Cohesion: 0.15
Nodes (8): audit(), build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval()

### Community 17 - "audit.py"
Cohesion: 0.16
Nodes (12): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+4 more)

### Community 18 - "dense"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.13
Nodes (16): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document() (+8 more)

### Community 20 - "corpus/build.py"
Cohesion: 0.16
Nodes (10): save_jsonl(), build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), get_engine() (+2 more)

### Community 23 - "compare_dev_hybrid.py"
Cohesion: 0.07
Nodes (27): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), bundle_rows() (+19 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.12
Nodes (10): main(), apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract() (+2 more)

### Community 25 - "bm25.py"
Cohesion: 0.32
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "audit.py"
Cohesion: 0.29
Nodes (5): audit_registry(), check_page_quality(), main(), PdfAudit, write_audit_report()

### Community 27 - "extractor.py"
Cohesion: 0.21
Nodes (7): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), ParseResult

### Community 28 - "LegalStructureParser"
Cohesion: 0.16
Nodes (5): is_article_intro_start(), LineInfo, join_text(), LegalStructureParser, make_chunk()

### Community 30 - "test_evaluation.py"
Cohesion: 0.19
Nodes (19): parse_record(), _chunk(), DummyRetriever, _record(), test_appendix_requires_verified_document_and_row(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+11 more)

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "api.py"
Cohesion: 0.17
Nodes (10): create_app(), answer(), retrieve(), search(), audit_claim(), messages(), normalized(), public_source() (+2 more)

### Community 33 - "Any"
Cohesion: 0.21
Nodes (3): ParagraphChunker, paragraph(), TestParagraphChunker

### Community 35 - "test_build.py"
Cohesion: 0.13
Nodes (17): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+9 more)

### Community 36 - "FixedSizeChunker"
Cohesion: 0.19
Nodes (3): FixedSizeChunker, fixed_size(), TestFixedSizeChunker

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

### Community 41 - "json"
Cohesion: 0.23
Nodes (8): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), main()

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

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

### Community 58 - "runtime.py"
Cohesion: 0.24
Nodes (6): load_artifacts(), load_runtime(), model_snapshot(), Runtime, verified_file(), test_stable_top_five()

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

### Community 67 - "retrieval.py"
Cohesion: 0.15
Nodes (12): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+4 more)

### Community 69 - "word.py"
Cohesion: 0.22
Nodes (9): _git_commit(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract(), build_word_registry(), _digest(), _save() (+1 more)

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.39
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "DocumentMeta"
Cohesion: 0.10
Nodes (13): _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected(), test_invalid_status_rejected() (+5 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "DenseIndex"
Cohesion: 0.12
Nodes (5): bm25(), dense(), hybrid(), build_dense_index(), DenseIndex

### Community 79 - "pytest"
Cohesion: 0.07
Nodes (17): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+9 more)

### Community 80 - "ClauseChunker"
Cohesion: 0.23
Nodes (3): ClauseChunker, clause(), TestClauseChunker

### Community 81 - "test_ocr.py"
Cohesion: 0.16
Nodes (8): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 84 - "plot_substitute_dev.py"
Cohesion: 0.42
Nodes (8): citation_chart(), labels(), latency_chart(), main(), outcome_chart(), paired_rate_chart(), shorten(), status_chart()

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "Any"
Cohesion: 0.26
Nodes (3): ArticleChunker, article(), TestArticleChunker

### Community 112 - "legal_rag/pipeline.py"
Cohesion: 0.22
Nodes (4): load_chunks(), main(), sha256_file(), _git_commit()

### Community 113 - "map_gold_to_chunks"
Cohesion: 0.23
Nodes (11): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping() (+3 more)

### Community 114 - "legal_aware.py"
Cohesion: 0.20
Nodes (5): _aggregate_source_metadata(), finish_clause(), join_text(), make_chunk(), _source_reference()

### Community 118 - "test_word.py"
Cohesion: 0.25
Nodes (4): test_failed_extraction_does_not_publish_partial_run(), test_registry_continues_clause_across_word_files(), test_word_build_preserves_locators_lists_and_input(), extract()

### Community 125 - "save_csv"
Cohesion: 0.25
Nodes (5): save_csv(), all_baselines(), clean(), legal_aware(), validate()

### Community 130 - "coverage.py"
Cohesion: 0.13
Nodes (11): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _first() (+3 more)

### Community 136 - "LegalLabelTesseractEngine"
Cohesion: 0.32
Nodes (3): LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache()

### Community 140 - "OcrUnavailable"
Cohesion: 0.17
Nodes (3): EasyOcrEngine, OcrUnavailable, test_get_engine_missing_dependency()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 707 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **64 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `Any`, `chunk.py`, `test_build.py`, `word.py`, `chunking/__init__.py`, `DocumentMeta`, `run_pipeline`, `_parser_chunk`, `TestChunkIdMetadataInvariant`, `legal_rag/pipeline.py`, `legal_aware.py`, `corpus/build.py`, `BaseChunker`, `compare_dev_hybrid.py`, `save_csv`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `cleaner.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._
- **Why does `DocumentMeta` connect `DocumentMeta` to `classifier.py`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `audit.py`, `corpus/build.py`, `compare_dev_hybrid.py`, `audit.py`, `extractor.py`, `LegalStructureParser`, `Any`, `test_build.py`, `FixedSizeChunker`, `LineClassifier`, `word.py`, `ClauseChunker`, `Any`, `legal_aware.py`, `test_word.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.10541310541310542 - nodes in this community are weakly interconnected._