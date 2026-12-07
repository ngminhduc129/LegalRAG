# Graph Report - LegalRAG  (2026-12-07)

## Corpus Check
- 661 files · ~527,003 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 182 file(s) not represented in the graph (top: .jsonl 161, .pkl 5, .pptx 5)
- WARNING: 182 of 906 files seen (20%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1589 nodes · 3419 edges · 134 communities (69 shown, 65 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 205 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `221e310e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- retrieval.py
- DenseIndex
- LineClassifier
- classifier.py
- config.py
- parse_legal_structure
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- corpus/__init__.py
- prompt.py
- ocr_labels.py
- base.yml
- study_clause_intro.py
- test_evaluation.py
- cleaner.py
- evaluate.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- BaseChunker
- audit.py
- compute_cer.py
- bm25.py
- DocumentMeta
- extractor.py
- LegalStructureParser
- PaddleEngine
- render_page
- documents
- build.py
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
- EasyOcrEngine
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- audit.py
- coverage.py
- measure_chunk_tokens.py
- ._collect_structure_title
- registry.py
- cnn
- legal-rag
- VLLM
- DenseIndex
- run_pipeline
- ClauseChunker
- test_ocr.py
- .parse_output
- audit_dev_pipeline.py
- ArticleChunker
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- get_engine
- hashlib
- RankedDev
- Any
- map.py
- test_word.py
- retrieval/__init__.py
- word.py
- TestLaborCode2019Benchmarks
- chunk.py
- TestChunkIdMetadataInvariant
- OperationDetector
- TestPageQuality

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 56 edges
2. `LegalAwareChunker` - 38 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `BM25Index` - 24 edges
7. `resolve_document()` - 24 edges
8. `extract_pdf_lines()` - 23 edges
9. `FixedSizeChunker` - 22 edges
10. `DenseIndex` - 22 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `QwenGenerator`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/generation/generator.py
- `run_vietocr_on_images()` --calls--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `TestChunkIdMetadataInvariant` --uses--> `LegalAwareChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `test_parse_record_requires_references()` --uses--> `QASchemaError`  [INFERRED]
  tests/unit/test_evaluation.py → src/legal_rag/qa/schema.py
- `collect_new_chunks()` --calls--> `DocumentMeta`  [INFERRED]
  scripts/study_clause_intro.py → src/legal_rag/corpus/registry.py

## Import Cycles
- None detected.

## Communities (134 total, 65 thin omitted)

### Community 0 - "retrieval.py"
Cohesion: 0.14
Nodes (14): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+6 more)

### Community 1 - "DenseIndex"
Cohesion: 0.14
Nodes (5): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (18): clean_line(), extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount() (+10 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.10
Nodes (7): is_ref_like_title(), parse_legal_structure(), ParseResult, _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.07
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.14
Nodes (5): BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 11 - "prompt.py"
Cohesion: 0.11
Nodes (14): GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired(), normalize_article() (+6 more)

### Community 12 - "ocr_labels.py"
Cohesion: 0.16
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.18
Nodes (15): bundle_rows(), compare(), prepare(), read_generation(), apply_repair(), collect_new_chunks(), compact(), missing_context() (+7 more)

### Community 15 - "test_evaluation.py"
Cohesion: 0.22
Nodes (16): parse_record(), _chunk(), DummyRetriever, _record(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks(), test_coverage_report_roundtrip() (+8 more)

### Community 16 - "cleaner.py"
Cohesion: 0.10
Nodes (11): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), load_chunks(), remove_known_footnote_number() (+3 more)

### Community 17 - "evaluate.py"
Cohesion: 0.17
Nodes (7): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval()

### Community 18 - "retrieve.py"
Cohesion: 0.10
Nodes (8): main(), pipeline(), bm25(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.17
Nodes (13): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page() (+5 more)

### Community 20 - ".chunk"
Cohesion: 0.15
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "audit.py"
Cohesion: 0.17
Nodes (11): audit_pdf(), count_binary_corruption(), _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf(), test_audit_ocrs_page_with_header_only_text_layer() (+3 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.12
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - "bm25.py"
Cohesion: 0.23
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "DocumentMeta"
Cohesion: 0.18
Nodes (5): make_chunk(), DocumentMeta, resolve_document(), test_metadata_fields_are_copied(), test_resolve_accepts_document_meta()

### Community 27 - "extractor.py"
Cohesion: 0.14
Nodes (10): check_page_quality(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), _git_commit() (+2 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.13
Nodes (5): LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 30 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "build.py"
Cohesion: 0.15
Nodes (9): _safe_id_part(), build_document(), DocumentBuildResult, _make_chunker(), run_corpus_build(), _sha256(), validate_chunk_id_invariant(), test_validate_chunk_id_invariant_skips_appendix() (+1 more)

### Community 35 - "test_build.py"
Cohesion: 0.15
Nodes (16): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+8 more)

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
Cohesion: 0.18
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

### Community 67 - "audit.py"
Cohesion: 0.23
Nodes (6): audit(), audit_registry(), main(), PageAudit, PdfAudit, write_audit_report()

### Community 68 - "coverage.py"
Cohesion: 0.15
Nodes (12): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), load_qa() (+4 more)

### Community 69 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "registry.py"
Cohesion: 0.13
Nodes (9): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_invalid_date_rejected(), test_invalid_status_rejected(), test_registry_loads_all_documents(), test_resolve_unknown_id_is_neutral() (+1 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "DenseIndex"
Cohesion: 0.12
Nodes (6): bm25(), dense(), hybrid(), dense(), build_dense_index(), DenseIndex

### Community 79 - "run_pipeline"
Cohesion: 0.07
Nodes (18): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+10 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.13
Nodes (9): ocr_document(), _one(), FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi() (+1 more)

### Community 83 - "audit_dev_pipeline.py"
Cohesion: 0.26
Nodes (8): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), read_jsonl()

### Community 84 - "ArticleChunker"
Cohesion: 0.15
Nodes (6): _aggregate_source_metadata(), ArticleChunker, finish_clause(), join_text(), _source_reference(), TestArticleChunker

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "get_engine"
Cohesion: 0.12
Nodes (8): _resolve_ocr_pages(), get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrUnavailable, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency()

### Community 112 - "hashlib"
Cohesion: 0.19
Nodes (4): load_chunks(), main(), sha256_file(), main()

### Community 115 - "map.py"
Cohesion: 0.20
Nodes (9): map_gold(), _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key() (+1 more)

### Community 116 - "test_word.py"
Cohesion: 0.25
Nodes (4): test_failed_extraction_does_not_publish_partial_run(), test_registry_continues_clause_across_word_files(), test_word_build_preserves_locators_lists_and_input(), extract()

### Community 118 - "word.py"
Cohesion: 0.27
Nodes (8): _git_commit(), build_word(), chunk_paragraphs(), _extract(), build_word_registry(), _digest(), _save(), _segments()

### Community 125 - "chunk.py"
Cohesion: 0.20
Nodes (10): save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean(), fixed_size(), legal_aware() (+2 more)

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 653 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `classifier.py`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `study_clause_intro.py`, `audit.py`, `extractor.py`, `LegalStructureParser`, `build.py`, `Any`, `test_build.py`, `FixedSizeChunker`, `audit.py`, `registry.py`, `ClauseChunker`, `ArticleChunker`, `get_engine`, `test_word.py`, `word.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `retrieval.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13793103448275862 - nodes in this community are weakly interconnected._
- **Why does `LegalStructureParser` connect `LegalStructureParser` to `LineClassifier`, `classifier.py`, `parse_legal_structure`, `._collect_structure_title`, `._has_distribution_list`, `DocumentMeta`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.1368421052631579 - nodes in this community are weakly interconnected._