# Graph Report - LegalRAG  (2026-12-09)

## Corpus Check
- 686 files · ~606,462 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 187 file(s) not represented in the graph (top: .jsonl 162, .pkl 5, .pptx 5)

## Summary
- 1794 nodes · 3865 edges · 133 communities (68 shown, 65 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 259 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1c3ca8b0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- DenseIndex
- test_serving.py
- classifier.py
- config.py
- parse_legal_structure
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
- DenseIndex
- ocr_page
- ocr.py
- Metrics
- BaseChunker
- compare_dev_hybrid.py
- compute_cer.py
- pathlib
- chunking/__init__.py
- legal_aware.py
- LegalStructureParser
- PaddleEngine
- retrieval.py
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
- test_pipeline.py
- OcrUnavailable
- OperationDetector
- measure_chunk_tokens.py
- DocumentMeta
- cnn
- legal-rag
- VLLM
- build_dense_index
- pytest
- ClauseChunker
- test_ocr.py
- .parse_output
- _resolve_ocr_pages
- plot_substitute_dev.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- Any
- test_retrieval.py
- combine.py
- retrieval/__init__.py
- TestLaborCode2019Benchmarks
- chunk.py
- _safe_id_part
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
9. `FixedSizeChunker` - 22 edges
10. `DenseIndex` - 22 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `Qwen`  [INFERRED]
  scripts/compare_substitute_dev.py → src/legal_rag/serving/api.py
- `test_http_and_evidence()` --uses--> `Qwen`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `test_qwen_defaults()` --uses--> `Qwen`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `test_ui_is_served()` --calls--> `create_app()`  [EXTRACTED]
  tests/unit/test_serving.py → src/legal_rag/serving/api.py
- `test_locked_profile()` --calls--> `from_lock()`  [INFERRED]
  tests/unit/test_serving.py → src/legal_rag/serving/profile.py

## Import Cycles
- None detected.

## Communities (133 total, 65 thin omitted)

### Community 0 - "re"
Cohesion: 0.06
Nodes (29): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+21 more)

### Community 1 - "DenseIndex"
Cohesion: 0.16
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 2 - "test_serving.py"
Cohesion: 0.13
Nodes (10): Qwen, chunk(), test_artifact_integrity(), test_locked_profile(), test_messages_match_frozen_runner(), test_qwen_defaults(), test_qwen_model_override(), test_rejected_claims() (+2 more)

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (14): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_signature_end() (+6 more)

### Community 4 - "config.py"
Cohesion: 0.10
Nodes (20): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+12 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.08
Nodes (9): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestPageQuality, TestParser (+1 more)

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.18
Nodes (3): BM25Index, tokenize_vietnamese(), TestBM25

### Community 10 - "api"
Cohesion: 0.05
Nodes (46): build, environment, healthcheck, image, ports, volumes, create_host_path, HF_HUB_OFFLINE (+38 more)

### Community 11 - "prompt.py"
Cohesion: 0.11
Nodes (13): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+5 more)

### Community 12 - "app.js"
Cohesion: 0.13
Nodes (30): ask(), assistantMessage(), banner, chat, checkHealth(), citationCard(), el(), ERROR_LABELS (+22 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "compare_substitute_dev.py"
Cohesion: 0.11
Nodes (21): aggregate(), allocate(), citation_scores(), git_commit(), main(), percentile(), preflight(), render_report() (+13 more)

### Community 15 - "json"
Cohesion: 0.18
Nodes (10): build(), digest(), load(), rows(), compare(), read(), rows(), write() (+2 more)

### Community 16 - "evaluate.py"
Cohesion: 0.08
Nodes (10): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), main() (+2 more)

### Community 17 - "audit.py"
Cohesion: 0.11
Nodes (18): audit(), audit_pdf(), audit_registry(), check_page_quality(), count_binary_corruption(), main(), PageAudit, PdfAudit (+10 more)

### Community 18 - "DenseIndex"
Cohesion: 0.11
Nodes (8): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), DenseIndex, HybridRetriever

### Community 19 - "ocr_page"
Cohesion: 0.20
Nodes (12): _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page(), OcrEngine (+4 more)

### Community 20 - "ocr.py"
Cohesion: 0.16
Nodes (5): _atomic_write_json(), _normalize_lang(), OcrError, render_page(), test_render_page()

### Community 23 - "compare_dev_hybrid.py"
Cohesion: 0.09
Nodes (24): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), bundle_rows() (+16 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.12
Nodes (10): main(), apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract() (+2 more)

### Community 25 - "pathlib"
Cohesion: 0.14
Nodes (8): load_chunks(), main(), sha256_file(), build_bm25_index(), fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "chunking/__init__.py"
Cohesion: 0.14
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 27 - "legal_aware.py"
Cohesion: 0.10
Nodes (12): join_text(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), is_page_number() (+4 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.07
Nodes (9): is_article_intro_start(), is_noise_line(), LineClassifier, LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState (+1 more)

### Community 30 - "retrieval.py"
Cohesion: 0.05
Nodes (55): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+47 more)

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "api.py"
Cohesion: 0.15
Nodes (10): create_app(), answer(), retrieve(), search(), audit_claim(), messages(), normalized(), public_source() (+2 more)

### Community 33 - "Any"
Cohesion: 0.23
Nodes (5): _aggregate_source_metadata(), finish_clause(), ParagraphChunker, _source_reference(), TestParagraphChunker

### Community 35 - "test_build.py"
Cohesion: 0.11
Nodes (21): build_document(), DocumentBuildResult, _make_chunker(), run_corpus_build(), _sha256(), _audit(), _document(), _lines() (+13 more)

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
Cohesion: 0.27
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

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.39
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "DocumentMeta"
Cohesion: 0.07
Nodes (18): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected() (+10 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "build_dense_index"
Cohesion: 0.22
Nodes (4): bm25(), dense(), hybrid(), build_dense_index()

### Community 79 - "pytest"
Cohesion: 0.10
Nodes (17): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+9 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (6): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint()

### Community 83 - "_resolve_ocr_pages"
Cohesion: 0.33
Nodes (4): _resolve_ocr_pages(), ocr_document(), _one(), test_ocr_document_selected_pages()

### Community 84 - "plot_substitute_dev.py"
Cohesion: 0.42
Nodes (8): citation_chart(), labels(), latency_chart(), main(), outcome_chart(), paired_rate_chart(), shorten(), status_chart()

### Community 110 - "VietOcrEngine"
Cohesion: 0.18
Nodes (3): VietOcrEngine, postprocess(), postprocess_lines()

### Community 113 - "combine.py"
Cohesion: 0.50
Nodes (3): agreement(), combine(), read()

### Community 125 - "chunk.py"
Cohesion: 0.15
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 136 - "LegalLabelTesseractEngine"
Cohesion: 0.21
Nodes (5): get_engine(), LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 721 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `re`, `Any`, `test_build.py`, `FixedSizeChunker`, `classifier.py`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `Any`, `ClauseChunker`, `audit.py`, `.test_registry_metadata_fills_missing_fields`, `_resolve_ocr_pages`, `compare_dev_hybrid.py`, `legal_aware.py`, `LegalStructureParser`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.05961538461538462 - nodes in this community are weakly interconnected._
- **Why does `Metrics` connect `Metrics` to `inference.py`, `evaluation.py`, `VLLM`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_serving.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._