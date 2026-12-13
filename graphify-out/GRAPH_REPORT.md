# Graph Report - LegalRAG  (2026-12-13)

## Corpus Check
- 2542 files · ~4,950,429 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 629 file(s) not represented in the graph (top: .jsonl 417, .pkl 69, .log 29)

## Summary
- 2805 nodes · 6027 edges · 175 communities (112 shown, 63 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 332 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ed5a3a31`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- hashlib
- FixedSizeChunker
- classifier.py
- config.py
- mapping
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- api
- prompt.py
- app.js
- base.yml
- compare_substitute_dev.py
- ocr_sections_1796038910678/run.py
- run_generator_dev.py
- audit.py
- shutil
- ocr_page
- legal_rag/pipeline.py
- Metrics
- chunking/__init__.py
- compare_dev_hybrid.py
- compute_cer.py
- .search
- chunking/__init__.py
- extractor.py
- LegalStructureParser
- PaddleEngine
- parse.py
- documents
- mapping
- LineClassifier
- BaseRetriever
- corpus/build.py
- coverage.py
- base.yaml
- retrieval
- default.yaml
- retrieval
- argparse
- llm
- TestDenseIndex
- variants
- DocumentMeta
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
- verify_serving.py
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- test_evaluation.py
- DenseIndex
- bm25.py
- measure_chunk_tokens.py
- hashlib
- cnn
- legal-rag
- VLLM
- word_pdf_1795788194670/audit.py
- pytest
- collections
- test_ocr.py
- .parse_output
- ocr_labels.py
- source.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- test_serving.py
- gen_qwen_clause_selective_20261205_a917ce_colab.py
- Any
- run_generator_dev.py
- gen_qwen_hybrid_rrf_dev_20261206_2cf419_colab.py
- subprocess
- docx_full_9f23cb/report.py
- TestLaborCode2019Benchmarks
- build_document
- runtime.py
- generate.py
- retrieve.py
- overview.mjs
- retrieval.py
- article-case.mjs
- cli/evaluate.py
- article-images.mjs
- TestChunkIdMetadataInvariant
- briefing.mjs
- pipeline.mjs
- zipfile
- run_corpus_build
- visuals.mjs
- api.py
- english.mjs
- full.mjs
- test_pipeline.py
- schema.py
- map.py
- docx_full_9f23cb/generate.py
- ocr_sections_1796038910678/read_layout.py
- extractor.py
- gen_qwen_pipeline_probes_20261206_5c8f0b_colab.py
- scope_remote.py
- scope_resume.py
- gen_qwen_clause_20261205_103059_65a760_colab.py
- gen_qwen_clause_heldout_20261205_105900_7ae97d_colab.py
- gen_qwen_prompt_20261204_062238_8e5c9b_colab.py
- reranker.py
- hybrid
- render_page
- Generator
- gen_qwen_prompt_20261204_065106_6573b0_colab.py
- test_forms.cjs
- OperationDetector
- qa.py
- test_retrieval.py
- inputs
- inputs
- edit.ps1
- dev/manifest.json
- get_engine

## God Nodes (most connected - your core abstractions)
1. `mapping` - 96 edges
2. `mapping` - 96 edges
3. `DocumentMeta` - 54 edges
4. `LegalAwareChunker` - 39 edges
5. `LegalStructureParser` - 32 edges
6. `parse_legal_structure()` - 27 edges
7. `build_document()` - 26 edges
8. `BM25Index` - 24 edges
9. `resolve_document()` - 24 edges
10. `main()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `test_generator_defaults()` --uses--> `Generator`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `test_model_mismatch_is_not_retried_by_serving()` --uses--> `GeneratorError`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `test_rate_limit_carries_retry_after()` --uses--> `GeneratorError`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `main()` --uses--> `Generator`  [INFERRED]
  scripts/compare_substitute_dev.py → src/legal_rag/serving/api.py
- `main()` --uses--> `Generator`  [INFERRED]
  scripts/run_generator_dev.py → src/legal_rag/serving/api.py

## Import Cycles
- None detected.

## Communities (175 total, 63 thin omitted)

### Community 0 - "re"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 1 - "hashlib"
Cohesion: 0.10
Nodes (21): sha(), read(), save(), sha(), checked(), checked(), checked(), checked() (+13 more)

### Community 2 - "FixedSizeChunker"
Cohesion: 0.22
Nodes (3): FixedSizeChunker, _make_chunker(), TestFixedSizeChunker

### Community 3 - "classifier.py"
Cohesion: 0.08
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 5 - "mapping"
Cohesion: 0.02
Nodes (96): mapping, D001, D002, D003, D004, D005, D006, D007 (+88 more)

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 7 - "LegalAwareChunker"
Cohesion: 0.12
Nodes (3): chunk(), LegalAwareChunker, TestStructureIdentity

### Community 8 - "_parser_chunk"
Cohesion: 0.07
Nodes (5): ClauseChunker, _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestClauseChunker, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.16
Nodes (4): BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "api"
Cohesion: 0.05
Nodes (44): build, depends_on, environment, healthcheck, image, ports, volumes, create_host_path (+36 more)

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (12): GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired(), _chunk() (+4 more)

### Community 12 - "app.js"
Cohesion: 0.13
Nodes (31): ask(), assistantMessage(), banner, chat, checkHealth(), citationCard(), el(), ERROR_LABELS (+23 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "compare_substitute_dev.py"
Cohesion: 0.12
Nodes (21): aggregate(), allocate(), citation_scores(), git_commit(), main(), percentile(), preflight(), render_report() (+13 more)

### Community 15 - "ocr_sections_1796038910678/run.py"
Cohesion: 0.11
Nodes (6): fold(), read(), score(), grouping(), norm(), read()

### Community 16 - "run_generator_dev.py"
Cohesion: 0.14
Nodes (20): call_generator(), reconcile_checkpoint(), RequestBudget, GeneratorError, FakeClient, metadata(), rate_limited(), test_budget_requires_positive_limit() (+12 more)

### Community 17 - "audit.py"
Cohesion: 0.11
Nodes (17): audit_pdf(), audit_registry(), check_page_quality(), count_binary_corruption(), main(), PageAudit, PdfAudit, _blank_pdf() (+9 more)

### Community 18 - "shutil"
Cohesion: 0.32
Nodes (7): _git_commit(), build_word(), _extract(), build_word_registry(), _digest(), _save(), _segments()

### Community 19 - "ocr_page"
Cohesion: 0.17
Nodes (14): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document() (+6 more)

### Community 20 - "legal_rag/pipeline.py"
Cohesion: 0.10
Nodes (16): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+8 more)

### Community 23 - "compare_dev_hybrid.py"
Cohesion: 0.11
Nodes (24): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), bundle_rows() (+16 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.14
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - ".search"
Cohesion: 0.13
Nodes (5): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 26 - "chunking/__init__.py"
Cohesion: 0.12
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 27 - "extractor.py"
Cohesion: 0.08
Nodes (11): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), _parse(), test_appendix_boundary_keeps_district_with_communes(), test_article_intro_parent_is_enclosing_section_or_root_even_after_children(), test_early_appendix_after_short_body_without_distribution_block() (+3 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.10
Nodes (6): is_article_intro_start(), LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "mapping"
Cohesion: 0.02
Nodes (96): mapping, D001, D002, D003, D004, D005, D006, D007 (+88 more)

### Community 35 - "corpus/build.py"
Cohesion: 0.15
Nodes (6): _safe_id_part(), DocumentBuildResult, validate_chunk_id_invariant(), chunk_paragraphs(), test_validate_chunk_id_invariant_skips_appendix(), TestSafeIdPart

### Community 36 - "coverage.py"
Cohesion: 0.28
Nodes (7): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index()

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

### Community 41 - "argparse"
Cohesion: 0.05
Nodes (40): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), agreement() (+32 more)

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "DocumentMeta"
Cohesion: 0.07
Nodes (19): join_text(), make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document() (+11 more)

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

### Community 58 - "verify_serving.py"
Cohesion: 0.18
Nodes (8): compare(), read(), rows(), write(), from_lock(), read_profile(), test_evaluation_profile_matches_lock(), test_locked_profile()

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

### Community 67 - "test_evaluation.py"
Cohesion: 0.19
Nodes (19): parse_record(), _chunk(), DummyRetriever, _record(), test_appendix_requires_verified_document_and_row(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+11 more)

### Community 69 - "bm25.py"
Cohesion: 0.21
Nodes (5): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index()

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.39
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "hashlib"
Cohesion: 0.06
Nodes (19): norm(), norm(), norm(), events(), events(), events(), events(), events() (+11 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "word_pdf_1795788194670/audit.py"
Cohesion: 0.25
Nodes (12): dump(), fold(), grams(), group(), index_text(), key(), loc(), match() (+4 more)

### Community 79 - "pytest"
Cohesion: 0.09
Nodes (17): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+9 more)

### Community 80 - "collections"
Cohesion: 0.10
Nodes (17): digest(), lines(), read(), save(), write_row(), digest(), lines(), norm() (+9 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "ocr_labels.py"
Cohesion: 0.12
Nodes (13): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), LegalLabelTesseractEngine (+5 more)

### Community 84 - "source.py"
Cohesion: 0.05
Nodes (31): read(), evidence(), strong(), draw(), fmt(), link(), refs(), bare() (+23 more)

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "test_serving.py"
Cohesion: 0.16
Nodes (12): chunk(), generator_with_post(), test_artifact_integrity(), test_complete_returns_response_metadata(), test_demo_verifies_point_with_its_retrieved_clause_intro(), test_empty_content_is_not_a_transport_error(), test_frozen_corpus_checkout(), test_generator_defaults() (+4 more)

### Community 112 - "gen_qwen_clause_selective_20261205_a917ce_colab.py"
Cohesion: 0.22
Nodes (6): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 113 - "Any"
Cohesion: 0.14
Nodes (7): _aggregate_source_metadata(), ArticleChunker, finish_clause(), ParagraphChunker, _source_reference(), TestArticleChunker, TestParagraphChunker

### Community 114 - "run_generator_dev.py"
Cohesion: 0.13
Nodes (21): aggregate(), append(), citation_scores(), drop_technical_errors(), error_summary(), load_checkpoint(), log_event(), main() (+13 more)

### Community 115 - "gen_qwen_hybrid_rrf_dev_20261206_2cf419_colab.py"
Cohesion: 0.22
Nodes (6): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 117 - "subprocess"
Cohesion: 0.08
Nodes (17): load(), save(), sha(), read(), sha(), write(), normalize(), read() (+9 more)

### Community 118 - "docx_full_9f23cb/report.py"
Cohesion: 0.22
Nodes (7): additional_report(), claims_table(), link(), P(), rank_metrics(), rate(), table()

### Community 125 - "build_document"
Cohesion: 0.17
Nodes (14): build_document(), _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+6 more)

### Community 128 - "runtime.py"
Cohesion: 0.17
Nodes (7): prepare_index(), load_artifacts(), load_runtime(), model_snapshot(), Runtime, verified_file(), test_stable_top_five()

### Community 130 - "retrieve.py"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 133 - "overview.mjs"
Cohesion: 0.07
Nodes (18): draft, final, labels, p, root, runs, s, w (+10 more)

### Community 134 - "retrieval.py"
Cohesion: 0.16
Nodes (12): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+4 more)

### Community 135 - "article-case.mjs"
Cohesion: 0.11
Nodes (20): box(), callout(), draft, final, fmt(), narrative(), notes(), p (+12 more)

### Community 136 - "cli/evaluate.py"
Cohesion: 0.25
Nodes (5): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval()

### Community 137 - "article-images.mjs"
Cohesion: 0.11
Nodes (20): box(), callout(), draft, final, fmt(), narrative(), notes(), p (+12 more)

### Community 139 - "briefing.mjs"
Cohesion: 0.11
Nodes (20): box(), callout(), draft, final, fmt(), narrative(), notes(), p (+12 more)

### Community 141 - "pipeline.mjs"
Cohesion: 0.11
Nodes (20): box(), callout(), draft, final, fmt(), narrative(), notes(), p (+12 more)

### Community 142 - "zipfile"
Cohesion: 0.24
Nodes (12): aggregate(), section(), support(), aggregate(), section(), support(), analyze(), decode() (+4 more)

### Community 143 - "run_corpus_build"
Cohesion: 0.20
Nodes (6): audit(), build(), build_docx(), write_audit_report(), run_corpus_build(), _sha256()

### Community 144 - "visuals.mjs"
Cohesion: 0.12
Nodes (19): callout(), draft, final, fmt(), narrative(), notes(), p, page() (+11 more)

### Community 145 - "api.py"
Cohesion: 0.12
Nodes (14): create_app(), answer(), retrieve(), search(), audit_claim(), messages(), normalized(), public_source() (+6 more)

### Community 146 - "english.mjs"
Cohesion: 0.13
Nodes (20): callout(), draft, final, fmt(), grid(), narrative(), notes(), p (+12 more)

### Community 147 - "full.mjs"
Cohesion: 0.13
Nodes (16): callout(), draft, final, fmt(), p, page(), pct(), rect() (+8 more)

### Community 149 - "schema.py"
Cohesion: 0.20
Nodes (6): _first(), normalize_article(), normalize_clause(), normalize_point(), QASchemaError, RelevantRef

### Community 150 - "map.py"
Cohesion: 0.23
Nodes (11): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping() (+3 more)

### Community 151 - "docx_full_9f23cb/generate.py"
Cohesion: 0.10
Nodes (12): citation_audit(), generate_batch(), log(), messages(), normalized(), prediction(), rendered_body(), citation_audit() (+4 more)

### Community 152 - "ocr_sections_1796038910678/read_layout.py"
Cohesion: 0.11
Nodes (13): distance(), load(), norm(), save(), sha(), candidate(), get(), process() (+5 more)

### Community 153 - "extractor.py"
Cohesion: 0.13
Nodes (11): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), __getattr__(), is_page_number(), ParseResult (+3 more)

### Community 154 - "gen_qwen_pipeline_probes_20261206_5c8f0b_colab.py"
Cohesion: 0.23
Nodes (7): append_rows(), citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 155 - "scope_remote.py"
Cohesion: 0.22
Nodes (6): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 156 - "scope_resume.py"
Cohesion: 0.23
Nodes (7): citation_audit(), generate_batch(), log(), messages(), normalized(), prediction(), rendered_body()

### Community 157 - "gen_qwen_clause_20261205_103059_65a760_colab.py"
Cohesion: 0.22
Nodes (6): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 158 - "gen_qwen_clause_heldout_20261205_105900_7ae97d_colab.py"
Cohesion: 0.22
Nodes (6): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body()

### Community 159 - "gen_qwen_prompt_20261204_062238_8e5c9b_colab.py"
Cohesion: 0.08
Nodes (11): citation_audit(), generate_batch(), messages(), normalized(), prediction(), norm(), save(), sha() (+3 more)

### Community 161 - "hybrid"
Cohesion: 0.32
Nodes (3): bm25(), dense(), hybrid()

### Community 162 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 163 - "Generator"
Cohesion: 0.39
Nodes (3): Generator, retry_after_seconds(), test_generator_model_override()

### Community 164 - "gen_qwen_prompt_20261204_065106_6573b0_colab.py"
Cohesion: 0.21
Nodes (5): citation_audit(), generate_batch(), messages(), normalized(), prediction()

### Community 165 - "test_forms.cjs"
Cohesion: 0.18
Nodes (5): assert, fs, load(), path, vm

### Community 169 - "inputs"
Cohesion: 0.25
Nodes (7): batch, inputs, all_legal_aware.jsonl, dev_citation_audit.jsonl, dev_no_article_numbers_20261203.jsonl, dev_predictions.jsonl, retrieval.json

### Community 170 - "inputs"
Cohesion: 0.25
Nodes (7): batch, inputs, all_legal_aware.jsonl, dev_citation_audit.jsonl, dev_no_article_numbers_20261203.jsonl, dev_predictions.jsonl, retrieval.json

### Community 173 - "dev/manifest.json"
Cohesion: 0.33
Nodes (5): notes, policy_change_after_row, rows_without_metadata, run_id, updated_at

### Community 174 - "get_engine"
Cohesion: 0.14
Nodes (7): _resolve_ocr_pages(), EasyOcrEngine, get_engine(), _normalize_lang(), OcrUnavailable, test_get_engine_missing_dependency(), test_get_engine_unknown()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1215 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `corpus/build.py`, `classifier.py`, `LegalAwareChunker`, `_parser_chunk`, `get_engine`, `Any`, `audit.py`, `shutil`, `compare_dev_hybrid.py`, `extractor.py`, `chunking/__init__.py`, `extractor.py`, `LegalStructureParser`, `build_document`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._
- **Why does `PaddleEngine` connect `PaddleEngine` to `ocr_page`, `get_engine`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `hashlib` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._
- **Why does `Metrics` connect `Metrics` to `inference.py`, `VLLM`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08084163898117387 - nodes in this community are weakly interconnected._