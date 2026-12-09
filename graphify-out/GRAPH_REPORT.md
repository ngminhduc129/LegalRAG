# Graph Report - LegalRAG  (2026-12-09)

## Corpus Check
- 688 files · ~631,270 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 187 file(s) not represented in the graph (top: .jsonl 162, .pkl 5, .pptx 5)

## Summary
- 1816 nodes · 3949 edges · 140 communities (77 shown, 63 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 263 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b8c12fed`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- DenseIndex
- retrieve.py
- classifier.py
- config.py
- TestPageQuality
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- api
- prompt.py
- app.js
- base.yml
- compare_substitute_dev.py
- json
- evaluate.py
- audit.py
- pathlib
- ocr_page
- test_evaluation.py
- Metrics
- BaseChunker
- compare_dev_hybrid.py
- compute_cer.py
- retrieval.py
- chunking/__init__.py
- extractor.py
- LegalStructureParser
- PaddleEngine
- run_generator_dev.py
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
- extractor.py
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
- coverage.py
- corpus/build.py
- DocumentMeta
- measure_chunk_tokens.py
- DocumentMeta
- cnn
- legal-rag
- VLLM
- argparse
- pytest
- ClauseChunker
- test_ocr.py
- .parse_output
- ocr_labels.py
- plot_substitute_dev.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- Any
- DenseIndex
- map.py
- audit.py
- LineClassifier
- schema.py
- word.py
- TestLaborCode2019Benchmarks
- chunk.py
- _parser_chunk
- generate.py
- bm25
- ._collect_structure_title
- test_word.py
- LegalLabelTesseractEngine
- TestChunkIdMetadataInvariant
- corpus/__init__.py
- EasyOcrEngine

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
- `test_generator_defaults()` --uses--> `Generator`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `main()` --calls--> `QwenGenerator`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/generation/generator.py
- `run_vietocr_on_images()` --calls--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `ArticleChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `_audit()` --uses--> `PdfAudit`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/audit.py

## Import Cycles
- None detected.

## Communities (140 total, 63 thin omitted)

### Community 0 - "re"
Cohesion: 0.12
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 1 - "DenseIndex"
Cohesion: 0.14
Nodes (5): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 2 - "retrieve.py"
Cohesion: 0.10
Nodes (8): main(), pipeline(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (18): clean_line(), extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount() (+10 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 9 - "BM25Index"
Cohesion: 0.12
Nodes (7): hybrid(), bm25(), BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "api"
Cohesion: 0.05
Nodes (46): build, environment, healthcheck, image, ports, volumes, create_host_path, GENERATOR_API_KEY (+38 more)

### Community 11 - "prompt.py"
Cohesion: 0.11
Nodes (14): GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired(), normalize_article() (+6 more)

### Community 12 - "app.js"
Cohesion: 0.13
Nodes (31): ask(), assistantMessage(), banner, chat, checkHealth(), citationCard(), el(), ERROR_LABELS (+23 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "compare_substitute_dev.py"
Cohesion: 0.12
Nodes (21): aggregate(), allocate(), citation_scores(), git_commit(), main(), percentile(), preflight(), render_report() (+13 more)

### Community 15 - "json"
Cohesion: 0.12
Nodes (15): load_chunks(), main(), sha256_file(), build(), digest(), load(), rows(), compare() (+7 more)

### Community 16 - "evaluate.py"
Cohesion: 0.14
Nodes (8): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), map_gold()

### Community 17 - "audit.py"
Cohesion: 0.16
Nodes (12): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+4 more)

### Community 18 - "pathlib"
Cohesion: 0.19
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 19 - "ocr_page"
Cohesion: 0.14
Nodes (15): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page() (+7 more)

### Community 20 - "test_evaluation.py"
Cohesion: 0.19
Nodes (19): parse_record(), _chunk(), DummyRetriever, _record(), test_appendix_requires_verified_document_and_row(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+11 more)

### Community 23 - "compare_dev_hybrid.py"
Cohesion: 0.11
Nodes (24): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), bundle_rows() (+16 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.11
Nodes (10): main(), apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract() (+2 more)

### Community 25 - "retrieval.py"
Cohesion: 0.16
Nodes (12): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+4 more)

### Community 26 - "chunking/__init__.py"
Cohesion: 0.09
Nodes (6): IdentityResolver, OperationDetector, StructureRecord, StructureRegistry, LegalAwareChunker, make_chunk()

### Community 27 - "extractor.py"
Cohesion: 0.10
Nodes (7): is_ref_like_title(), parse_legal_structure(), ParseResult, _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 28 - "LegalStructureParser"
Cohesion: 0.13
Nodes (5): LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 29 - "PaddleEngine"
Cohesion: 0.15
Nodes (3): OcrUnavailable, PaddleEngine, test_paddle_reading_order_uses_vertical_coordinates()

### Community 30 - "run_generator_dev.py"
Cohesion: 0.18
Nodes (13): aggregate(), append(), citation_scores(), load_checkpoint(), main(), percentile(), preflight(), rows() (+5 more)

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "api.py"
Cohesion: 0.09
Nodes (17): create_app(), answer(), retrieve(), search(), audit_claim(), messages(), normalized(), public_source() (+9 more)

### Community 34 - "BaseRetriever"
Cohesion: 0.10
Nodes (3): BaseRetriever, Reranker, run_reranker()

### Community 35 - "test_build.py"
Cohesion: 0.13
Nodes (17): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+9 more)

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
Cohesion: 0.33
Nodes (7): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of()

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "extractor.py"
Cohesion: 0.15
Nodes (9): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), _git_commit(), run_pipeline() (+1 more)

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

### Community 67 - "coverage.py"
Cohesion: 0.22
Nodes (8): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), RelevantRef

### Community 68 - "corpus/build.py"
Cohesion: 0.15
Nodes (11): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), validate_chunk_id_invariant(), ocr_document() (+3 more)

### Community 69 - "DocumentMeta"
Cohesion: 0.18
Nodes (4): DocumentMeta, resolve_document(), test_metadata_fields_are_copied(), test_resolve_accepts_document_meta()

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.39
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "DocumentMeta"
Cohesion: 0.14
Nodes (9): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_invalid_date_rejected(), test_invalid_status_rejected(), test_registry_loads_all_documents(), test_resolve_unknown_id_is_neutral() (+1 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "argparse"
Cohesion: 0.13
Nodes (5): agreement(), combine(), read(), main(), main()

### Community 79 - "pytest"
Cohesion: 0.07
Nodes (18): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+10 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (6): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint()

### Community 83 - "ocr_labels.py"
Cohesion: 0.16
Nodes (11): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+3 more)

### Community 84 - "plot_substitute_dev.py"
Cohesion: 0.22
Nodes (13): citation_chart(), labels(), latency_chart(), main(), outcome_chart(), paired_rate_chart(), shorten(), status_chart() (+5 more)

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "Any"
Cohesion: 0.15
Nodes (6): _aggregate_source_metadata(), ArticleChunker, finish_clause(), join_text(), _source_reference(), TestArticleChunker

### Community 113 - "map.py"
Cohesion: 0.30
Nodes (8): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping()

### Community 114 - "audit.py"
Cohesion: 0.22
Nodes (6): audit(), audit_registry(), check_page_quality(), main(), PdfAudit, write_audit_report()

### Community 117 - "schema.py"
Cohesion: 0.21
Nodes (6): _first(), load_qa(), normalize_point(), QARecord, QASchemaError, write_qa()

### Community 118 - "word.py"
Cohesion: 0.27
Nodes (8): _git_commit(), build_word(), chunk_paragraphs(), _extract(), build_word_registry(), _digest(), _save(), _segments()

### Community 125 - "chunk.py"
Cohesion: 0.15
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 134 - "test_word.py"
Cohesion: 0.25
Nodes (4): test_failed_extraction_does_not_publish_partial_run(), test_registry_continues_clause_across_word_files(), test_word_build_preserves_locators_lists_and_input(), extract()

### Community 136 - "LegalLabelTesseractEngine"
Cohesion: 0.18
Nodes (6): get_engine(), LegalLabelTesseractEngine, _normalize_lang(), TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency()

### Community 138 - "TestChunkIdMetadataInvariant"
Cohesion: 0.23
Nodes (3): _safe_id_part(), TestChunkIdMetadataInvariant, TestSafeIdPart

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 721 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Metrics` connect `Metrics` to `inference.py`, `evaluation.py`, `VLLM`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.12333333333333334 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `chunking/__init__.py` to `test_build.py`, `corpus/build.py`, `DocumentMeta`, `LegalAwareChunker`, `_parser_chunk`, `TestChunkIdMetadataInvariant`, `extractor.py`, `Any`, `BaseChunker`, `compare_dev_hybrid.py`, `word.py`, `chunk.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.1368421052631579 - nodes in this community are weakly interconnected._