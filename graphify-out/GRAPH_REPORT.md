# Graph Report - LegalRAG  (2026-12-13)

## Corpus Check
- 2535 files · ~4,949,421 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 614 file(s) not represented in the graph (top: .jsonl 407, .pkl 64, .log 29)

## Summary
- 2802 nodes · 6011 edges · 170 communities (107 shown, 63 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 327 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e72994e1`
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
- word_pdf_1795788194670/audit.py
- run_generator_dev.py
- audit.py
- word_pdf_1795788194670/run.py
- ocr_page
- extractor.py
- Metrics
- chunking/__init__.py
- compare_dev_hybrid.py
- compute_cer.py
- .search
- chunking/__init__.py
- extractor.py
- LegalStructureParser
- PaddleEngine
- os
- documents
- mapping
- reranker.py
- BaseRetriever
- test_build.py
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
- json
- pytest
- ClauseChunker
- test_ocr.py
- .parse_output
- ocr_labels.py
- source.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- test_serving.py
- hybrid
- Any
- gen_qwen_prompt_20261204_035105_7551fe_colab.py
- test_retrieval.py
- importlib_metadata
- corpus/build.py
- TestLaborCode2019Benchmarks
- chunk.py
- runtime.py
- generate.py
- retrieve.py
- overview.mjs
- retrieval.py
- article-case.mjs
- get_engine
- article-images.mjs
- TestChunkIdMetadataInvariant
- briefing.mjs
- pipeline.mjs
- zipfile
- test_run_generator_dev.py
- visuals.mjs
- api.py
- english.mjs
- full.mjs
- OperationDetector
- schema.py
- map.py
- docx_full_9f23cb/generate.py
- ocr_sections_1796038910678/read_layout.py
- corpus/__init__.py
- gen_qwen_pipeline_probes_20261206_5c8f0b_colab.py
- scope_remote.py
- scope_resume.py
- gen_qwen_clause_20261205_103059_65a760_colab.py
- gen_qwen_clause_heldout_20261205_105900_7ae97d_colab.py
- gen_qwen_clause_selective_20261205_a917ce_colab.py
- gen_qwen_prompt_20261204_062238_8e5c9b_colab.py
- gen_qwen_prompt_20261204_065106_6573b0_colab.py
- test_forms.cjs
- test_pipeline.py
- inputs
- inputs
- edit.ps1
- dev/manifest.json
- EasyOcrEngine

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
- `test_build_fails_on_chunk_id_invariant_violation()` --uses--> `ParseResult`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/parsing/parser.py
- `chunk()` --calls--> `parse_legal_structure()`  [INFERRED]
  output/docx_compare_1795667510268/measure.py → src/legal_rag/parsing/parser.py
- `main()` --calls--> `QwenGenerator`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/generation/generator.py
- `run_vietocr_on_images()` --calls--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `main()` --uses--> `Generator`  [INFERRED]
  scripts/compare_substitute_dev.py → src/legal_rag/serving/api.py

## Import Cycles
- None detected.

## Communities (170 total, 63 thin omitted)

### Community 0 - "re"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 1 - "hashlib"
Cohesion: 0.09
Nodes (27): sha(), digest(), checked(), checked(), checked(), checked(), load(), distance() (+19 more)

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (17): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_page_number() (+9 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 5 - "mapping"
Cohesion: 0.02
Nodes (96): mapping, D001, D002, D003, D004, D005, D006, D007 (+88 more)

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.14
Nodes (5): BM25Retriever, BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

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

### Community 15 - "word_pdf_1795788194670/audit.py"
Cohesion: 0.06
Nodes (25): additional_report(), claims_table(), link(), P(), rank_metrics(), rate(), table(), fold() (+17 more)

### Community 16 - "run_generator_dev.py"
Cohesion: 0.12
Nodes (26): aggregate(), append(), citation_scores(), drop_technical_errors(), error_summary(), load_checkpoint(), log_event(), main() (+18 more)

### Community 17 - "audit.py"
Cohesion: 0.10
Nodes (17): audit_pdf(), audit_registry(), check_page_quality(), count_binary_corruption(), main(), PageAudit, PdfAudit, _blank_pdf() (+9 more)

### Community 18 - "word_pdf_1795788194670/run.py"
Cohesion: 0.22
Nodes (7): read(), run(), save(), sha(), task(), build_word(), _extract()

### Community 19 - "ocr_page"
Cohesion: 0.16
Nodes (15): _resolve_ocr_pages(), _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages() (+7 more)

### Community 20 - "extractor.py"
Cohesion: 0.09
Nodes (13): lines(), pdf(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus() (+5 more)

### Community 23 - "compare_dev_hybrid.py"
Cohesion: 0.11
Nodes (24): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), bundle_rows() (+16 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.15
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - ".search"
Cohesion: 0.14
Nodes (5): DenseRetriever, HybridEvaluatorRetriever, rrf_fusion(), weighted_fusion(), TestHybridFusion

### Community 26 - "chunking/__init__.py"
Cohesion: 0.16
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 27 - "extractor.py"
Cohesion: 0.08
Nodes (8): is_ref_like_title(), _parse(), test_appendix_boundary_keeps_district_with_communes(), test_article_intro_parent_is_enclosing_section_or_root_even_after_children(), test_early_appendix_after_short_body_without_distribution_block(), TestClassifier, TestEdgeCases, TestParser

### Community 28 - "LegalStructureParser"
Cohesion: 0.09
Nodes (7): is_article_intro_start(), is_noise_line(), LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 30 - "os"
Cohesion: 0.09
Nodes (11): audit(), build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval() (+3 more)

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "mapping"
Cohesion: 0.02
Nodes (96): mapping, D001, D002, D003, D004, D005, D006, D007 (+88 more)

### Community 35 - "test_build.py"
Cohesion: 0.10
Nodes (22): build_document(), DocumentBuildResult, _make_chunker(), run_corpus_build(), _sha256(), _audit(), _document(), _lines() (+14 more)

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
Cohesion: 0.08
Nodes (19): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), agreement() (+11 more)

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "DocumentMeta"
Cohesion: 0.07
Nodes (18): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected() (+10 more)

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

### Community 68 - "DenseIndex"
Cohesion: 0.12
Nodes (4): build_dense_index(), DenseIndex, HybridRetriever, run_hybrid_retrieval()

### Community 69 - "bm25.py"
Cohesion: 0.32
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "hashlib"
Cohesion: 0.05
Nodes (22): norm(), norm(), norm(), events(), events(), events(), events(), events() (+14 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "json"
Cohesion: 0.05
Nodes (36): lines(), read(), save(), read(), save(), sha(), digest(), lines() (+28 more)

### Community 79 - "pytest"
Cohesion: 0.09
Nodes (17): _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches(), PatchError, _stripped_blob() (+9 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "ocr_labels.py"
Cohesion: 0.21
Nodes (9): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+1 more)

### Community 84 - "source.py"
Cohesion: 0.05
Nodes (31): read(), evidence(), strong(), draw(), fmt(), link(), refs(), bare() (+23 more)

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "test_serving.py"
Cohesion: 0.11
Nodes (17): Generator, retry_after_seconds(), test_recover_label(), chunk(), generator_with_post(), test_artifact_integrity(), test_complete_returns_response_metadata(), test_empty_content_is_not_a_transport_error() (+9 more)

### Community 112 - "hybrid"
Cohesion: 0.32
Nodes (3): bm25(), dense(), hybrid()

### Community 113 - "Any"
Cohesion: 0.13
Nodes (7): _aggregate_source_metadata(), ArticleChunker, finish_clause(), ParagraphChunker, _source_reference(), TestArticleChunker, TestParagraphChunker

### Community 114 - "gen_qwen_prompt_20261204_035105_7551fe_colab.py"
Cohesion: 0.21
Nodes (5): citation_audit(), generate_batch(), messages(), normalized(), prediction()

### Community 115 - "test_retrieval.py"
Cohesion: 0.29
Nodes (3): _validity_label(), test_indexes_and_evaluator_select_the_same_corpus(), test_result_validity_uses_metadata_and_as_of_date()

### Community 117 - "importlib_metadata"
Cohesion: 0.09
Nodes (17): load(), save(), sha(), read(), sha(), write(), normalize(), read() (+9 more)

### Community 118 - "corpus/build.py"
Cohesion: 0.09
Nodes (10): join_text(), _safe_id_part(), _git_commit(), validate_chunk_id_invariant(), chunk_paragraphs(), build_word_registry(), _digest(), _save() (+2 more)

### Community 125 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 128 - "runtime.py"
Cohesion: 0.16
Nodes (7): prepare_index(), load_artifacts(), load_runtime(), model_snapshot(), Runtime, verified_file(), test_stable_top_five()

### Community 130 - "retrieve.py"
Cohesion: 0.26
Nodes (5): bm25(), dense(), _display_results(), hybrid(), rerank()

### Community 133 - "overview.mjs"
Cohesion: 0.07
Nodes (18): draft, final, labels, p, root, runs, s, w (+10 more)

### Community 134 - "retrieval.py"
Cohesion: 0.20
Nodes (10): _aggregate(), build_retriever(), _dcg(), evaluate_retrieval(), is_relevant(), QueryResult, _ref_matches_chunk(), retrieval_eval_report() (+2 more)

### Community 135 - "article-case.mjs"
Cohesion: 0.11
Nodes (20): box(), callout(), draft, final, fmt(), narrative(), notes(), p (+12 more)

### Community 136 - "get_engine"
Cohesion: 0.11
Nodes (9): get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrError, OcrUnavailable, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency() (+1 more)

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
Cohesion: 0.16
Nodes (14): aggregate(), section(), support(), aggregate(), section(), support(), analyze(), decode() (+6 more)

### Community 143 - "test_run_generator_dev.py"
Cohesion: 0.17
Nodes (15): call_generator(), RequestBudget, GeneratorError, FakeClient, metadata(), rate_limited(), test_budget_requires_positive_limit(), test_budget_stops_before_extra_request() (+7 more)

### Community 144 - "visuals.mjs"
Cohesion: 0.12
Nodes (19): callout(), draft, final, fmt(), narrative(), notes(), p, page() (+11 more)

### Community 145 - "api.py"
Cohesion: 0.14
Nodes (11): create_app(), answer(), retrieve(), search(), audit_claim(), messages(), normalized(), public_source() (+3 more)

### Community 146 - "english.mjs"
Cohesion: 0.13
Nodes (20): callout(), draft, final, fmt(), grid(), narrative(), notes(), p (+12 more)

### Community 147 - "full.mjs"
Cohesion: 0.13
Nodes (16): callout(), draft, final, fmt(), p, page(), pct(), rect() (+8 more)

### Community 149 - "schema.py"
Cohesion: 0.20
Nodes (7): _first(), normalize_article(), normalize_clause(), normalize_point(), QARecord, QASchemaError, write_qa()

### Community 150 - "map.py"
Cohesion: 0.20
Nodes (9): map_gold(), _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key() (+1 more)

### Community 151 - "docx_full_9f23cb/generate.py"
Cohesion: 0.21
Nodes (7): citation_audit(), generate_batch(), log(), messages(), normalized(), prediction(), rendered_body()

### Community 152 - "ocr_sections_1796038910678/read_layout.py"
Cohesion: 0.26
Nodes (8): candidate(), get(), process(), candidate(), get(), process(), render_page(), test_render_page()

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

### Community 159 - "gen_qwen_clause_selective_20261205_a917ce_colab.py"
Cohesion: 0.07
Nodes (15): citation_audit(), generate_batch(), messages(), normalized(), prediction(), rendered_body(), citation_audit(), generate_batch() (+7 more)

### Community 163 - "gen_qwen_prompt_20261204_062238_8e5c9b_colab.py"
Cohesion: 0.21
Nodes (5): citation_audit(), generate_batch(), messages(), normalized(), prediction()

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

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1213 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `test_build.py`, `classifier.py`, `LegalAwareChunker`, `_parser_chunk`, `ClauseChunker`, `Any`, `audit.py`, `ocr_page`, `extractor.py`, `word_pdf_1795788194670/run.py`, `corpus/build.py`, `compare_dev_hybrid.py`, `LegalStructureParser`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.12666666666666668 - nodes in this community are weakly interconnected._
- **Why does `TestDenseIndex` connect `TestDenseIndex` to `test_retrieval.py`, `DenseIndex`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `hashlib` be split into smaller, more focused modules?**
  _Cohesion score 0.08571428571428572 - nodes in this community are weakly interconnected._
- **Why does `PaddleEngine` connect `PaddleEngine` to `get_engine`, `ocr_page`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08599033816425121 - nodes in this community are weakly interconnected._