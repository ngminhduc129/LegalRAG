# Graph Report - LegalRAG  (2026-12-08)

## Corpus Check
- 677 files · ~595,776 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 186 file(s) not represented in the graph (top: .jsonl 162, .pkl 5, .pptx 5)

## Summary
- 1712 nodes · 3665 edges · 146 communities (75 shown, 71 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 238 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b7755f2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- resolve_document
- DenseIndex
- LineClassifier
- classifier.py
- config.py
- parse_legal_structure
- re
- LegalAwareChunker
- _parser_chunk
- BM25Index
- api
- prompt.py
- ocr_labels.py
- base.yml
- study_clause_intro.py
- json
- evaluate.py
- audit.py
- dense
- ocr_page
- .chunk
- Metrics
- BaseChunker
- argparse
- compute_cer.py
- bm25.py
- ParserState
- parser.py
- LegalStructureParser
- PaddleEngine
- test_evaluation.py
- documents
- test_serving.py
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
- corpus/build.py
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- retrieval.py
- schema.py
- word.py
- measure_chunk_tokens.py
- DocumentMeta
- cnn
- legal-rag
- VLLM
- hybrid
- patches.py
- ClauseChunker
- test_ocr.py
- .parse_output
- audit_dev_pipeline.py
- test_retrieval.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- Any
- hashlib
- map_gold_to_chunks
- ocr.py
- retrieve.py
- retrieval/__init__.py
- test_pipeline.py
- TestLaborCode2019Benchmarks
- chunk.py
- pytest
- DenseIndex
- coverage.py
- legal_aware.py
- TestPageQuality
- make_chunk
- LegalLabelTesseractEngine
- test_word.py
- TestChunkIdMetadataInvariant
- render_page
- EasyOcrEngine
- .parse
- RankedDev
- map_gold
- corpus/__init__.py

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
- `compare()` --calls--> `screen()`  [INFERRED]
  scripts/verify_serving.py → src/legal_rag/serving/grounding.py
- `compare()` --calls--> `from_lock()`  [INFERRED]
  scripts/verify_serving.py → src/legal_rag/serving/profile.py
- `compare()` --calls--> `read_profile()`  [INFERRED]
  scripts/verify_serving.py → src/legal_rag/serving/profile.py
- `compare()` --calls--> `load_runtime()`  [INFERRED]
  scripts/verify_serving.py → src/legal_rag/serving/runtime.py
- `main()` --calls--> `QwenGenerator`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/generation/generator.py

## Import Cycles
- None detected.

## Communities (146 total, 71 thin omitted)

### Community 0 - "resolve_document"
Cohesion: 0.21
Nodes (4): lines(), pdf(), load_patches(), test_load_patches_directory_filters_document()

### Community 1 - "DenseIndex"
Cohesion: 0.15
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 3 - "classifier.py"
Cohesion: 0.07
Nodes (14): extract_article_number(), has_signature_title_anywhere(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_signature_end(), is_signature_start() (+6 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.11
Nodes (7): clean_line(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "re"
Cohesion: 0.06
Nodes (23): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), load_chunks(), remove_known_footnote_number() (+15 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.15
Nodes (4): BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "api"
Cohesion: 0.05
Nodes (44): build, environment, healthcheck, image, ports, volumes, create_host_path, HF_HUB_OFFLINE (+36 more)

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (13): GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired(), normalize_clause() (+5 more)

### Community 12 - "ocr_labels.py"
Cohesion: 0.17
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.18
Nodes (15): bundle_rows(), compare(), prepare(), read_generation(), apply_repair(), collect_new_chunks(), compact(), missing_context() (+7 more)

### Community 15 - "json"
Cohesion: 0.16
Nodes (7): agreement(), combine(), read(), compare(), read(), rows(), write()

### Community 16 - "evaluate.py"
Cohesion: 0.16
Nodes (8): audit(), build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval()

### Community 17 - "audit.py"
Cohesion: 0.12
Nodes (17): audit_pdf(), audit_registry(), check_page_quality(), count_binary_corruption(), main(), PageAudit, PdfAudit, write_audit_report() (+9 more)

### Community 18 - "dense"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.17
Nodes (13): _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document(), _one() (+5 more)

### Community 20 - ".chunk"
Cohesion: 0.16
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "argparse"
Cohesion: 0.15
Nodes (3): main(), main(), levenshtein()

### Community 24 - "compute_cer.py"
Cohesion: 0.15
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - "bm25.py"
Cohesion: 0.27
Nodes (3): fingerprint(), save_index(), validate_index()

### Community 27 - "parser.py"
Cohesion: 0.11
Nodes (11): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), is_page_number(), ParseResult (+3 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.19
Nodes (3): is_article_intro_start(), LineInfo, LegalStructureParser

### Community 30 - "test_evaluation.py"
Cohesion: 0.19
Nodes (18): parse_record(), _chunk(), DummyRetriever, _record(), test_appendix_requires_verified_document_and_row(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+10 more)

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "test_serving.py"
Cohesion: 0.07
Nodes (25): create_app(), answer(), retrieve(), search(), Qwen, audit_claim(), messages(), normalized() (+17 more)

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

### Community 58 - "corpus/build.py"
Cohesion: 0.16
Nodes (10): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), validate_chunk_id_invariant(), get_engine() (+2 more)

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
Cohesion: 0.17
Nodes (14): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+6 more)

### Community 68 - "schema.py"
Cohesion: 0.23
Nodes (6): _first(), load_qa(), normalize_point(), QARecord, QASchemaError, write_qa()

### Community 69 - "word.py"
Cohesion: 0.25
Nodes (9): _git_commit(), load_registry(), build_word(), chunk_paragraphs(), _extract(), build_word_registry(), _digest(), _save() (+1 more)

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "DocumentMeta"
Cohesion: 0.09
Nodes (13): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, RegistryError, resolve_document(), test_invalid_date_rejected(), test_invalid_status_rejected() (+5 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "hybrid"
Cohesion: 0.24
Nodes (3): bm25(), dense(), hybrid()

### Community 79 - "patches.py"
Cohesion: 0.18
Nodes (7): _apply_one(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), PatchError, _stripped_blob(), normalize_vi()

### Community 80 - "ClauseChunker"
Cohesion: 0.24
Nodes (3): ClauseChunker, finish_clause(), TestClauseChunker

### Community 81 - "test_ocr.py"
Cohesion: 0.16
Nodes (8): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "audit_dev_pipeline.py"
Cohesion: 0.29
Nodes (8): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), read_jsonl()

### Community 112 - "hashlib"
Cohesion: 0.22
Nodes (7): load_chunks(), main(), sha256_file(), build(), digest(), load(), rows()

### Community 113 - "map_gold_to_chunks"
Cohesion: 0.30
Nodes (8): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping()

### Community 114 - "ocr.py"
Cohesion: 0.18
Nodes (4): _atomic_write_json(), _normalize_lang(), postprocess(), postprocess_lines()

### Community 125 - "chunk.py"
Cohesion: 0.19
Nodes (10): save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean(), fixed_size(), legal_aware() (+2 more)

### Community 128 - "pytest"
Cohesion: 0.42
Nodes (6): apply_page_patches(), _line(), test_bad_anchor_raises(), test_missing_page_raises(), test_page86_patch_matches_ocr_evidence(), test_replace_page_between_anchors()

### Community 129 - "DenseIndex"
Cohesion: 0.14
Nodes (4): load_chunks(), build_dense_index(), DenseIndex, HybridRetriever

### Community 130 - "coverage.py"
Cohesion: 0.24
Nodes (8): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), normalize_article()

### Community 133 - "legal_aware.py"
Cohesion: 0.18
Nodes (5): _aggregate_source_metadata(), join_text(), _safe_id_part(), _source_reference(), TestSafeIdPart

### Community 136 - "LegalLabelTesseractEngine"
Cohesion: 0.24
Nodes (3): LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache()

### Community 137 - "test_word.py"
Cohesion: 0.25
Nodes (4): test_failed_extraction_does_not_publish_partial_run(), test_registry_continues_clause_across_word_files(), test_word_build_preserves_locators_lists_and_input(), extract()

### Community 139 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 702 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **71 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `Any`, `test_build.py`, `FixedSizeChunker`, `legal_aware.py`, `word.py`, `LegalAwareChunker`, `make_chunk`, `parse_legal_structure`, `_parser_chunk`, `test_word.py`, `study_clause_intro.py`, `Any`, `ClauseChunker`, `audit.py`, `corpus/build.py`, `parser.py`, `LegalStructureParser`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07112375533428165 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `test_build.py`, `legal_aware.py`, `re`, `DocumentMeta`, `word.py`, `_parser_chunk`, `TestChunkIdMetadataInvariant`, `study_clause_intro.py`, `.chunk`, `BaseChunker`, `corpus/build.py`, `parser.py`, `chunk.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `config.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10420168067226891 - nodes in this community are weakly interconnected._