# Graph Report - LegalRAG  (2026-12-06)

## Corpus Check
- 654 files · ~521,479 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 134 file(s) not represented in the graph (top: .jsonl 115, .pptx 5, .pkl 4)

## Summary
- 1565 nodes · 3341 edges · 131 communities (71 shown, 60 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 206 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b8c82371`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- retrieval.py
- DenseIndex
- map.py
- classifier.py
- config.py
- parse_legal_structure
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- prompt.py
- cleaner.py
- base.yml
- study_clause_intro.py
- test_evaluation.py
- evaluate.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- BaseChunker
- audit_pdf
- compute_cer.py
- DenseIndex
- DocumentMeta
- build.py
- LegalStructureParser
- PaddleEngine
- json
- documents
- schema.py
- coverage.py
- BaseRetriever
- test_build.py
- build_colab_embeddings.py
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
- build_document
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- audit.py
- get_engine
- measure_chunk_tokens.py
- pytest
- cnn
- legal-rag
- VLLM
- hybrid
- run_pipeline
- Reranker
- test_ocr.py
- .parse_output
- test_retrieval.py
- _resolve_ocr_pages
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- EasyOcrEngine
- test_build_fails_on_chunk_id_invariant_violation
- RankedDev
- main.py
- ocr_labels.py
- render_page
- test_word.py
- TestLaborCode2019Benchmarks
- build_word
- chunk.py
- check_page_quality
- TestChunkIdMetadataInvariant

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 55 edges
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
- `prepare()` --calls--> `evaluate_retrieval()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/evaluation/retrieval.py
- `prepare()` --calls--> `is_relevant()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/evaluation/retrieval.py
- `prepare()` --calls--> `load_qa()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/qa/schema.py
- `prepare()` --calls--> `BM25Index`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/retrieval/bm25.py
- `prepare()` --calls--> `fingerprint()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/retrieval/chunks.py

## Import Cycles
- None detected.

## Communities (131 total, 60 thin omitted)

### Community 0 - "retrieval.py"
Cohesion: 0.12
Nodes (15): _aggregate(), BM25Retriever, build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant() (+7 more)

### Community 1 - "DenseIndex"
Cohesion: 0.15
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 2 - "map.py"
Cohesion: 0.21
Nodes (9): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping() (+1 more)

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (15): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+7 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.10
Nodes (8): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "validator.py"
Cohesion: 0.15
Nodes (8): _chunk_articles(), is_short_title(), is_truncated_title(), PostParseValidator, validate_chunks(), ValidationIssue, ValidationReport, TestValidator

### Community 8 - "_parser_chunk"
Cohesion: 0.09
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.18
Nodes (3): BM25Index, tokenize_vietnamese(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.19
Nodes (8): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), is_page_number(), ParseResult

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (14): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+6 more)

### Community 12 - "cleaner.py"
Cohesion: 0.12
Nodes (12): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+4 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.27
Nodes (12): prepare(), apply_repair(), collect_new_chunks(), compact(), missing_context(), nfc(), passage(), prepare() (+4 more)

### Community 15 - "test_evaluation.py"
Cohesion: 0.25
Nodes (14): _chunk(), DummyRetriever, _record(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks(), test_coverage_report_roundtrip(), test_load_chunks_filters_appendix() (+6 more)

### Community 17 - "evaluate.py"
Cohesion: 0.16
Nodes (8): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), _git_commit()

### Community 18 - "retrieve.py"
Cohesion: 0.17
Nodes (8): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), DenseIndex, HybridRetriever

### Community 19 - "ocr_page"
Cohesion: 0.16
Nodes (13): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page() (+5 more)

### Community 20 - ".chunk"
Cohesion: 0.16
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 22 - "BaseChunker"
Cohesion: 0.08
Nodes (6): BaseChunker, OperationDetector, join_text(), make_chunk(), _safe_id_part(), TestSafeIdPart

### Community 23 - "audit_pdf"
Cohesion: 0.16
Nodes (11): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+3 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.11
Nodes (10): main(), apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract() (+2 more)

### Community 25 - "DenseIndex"
Cohesion: 0.21
Nodes (5): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index()

### Community 26 - "DocumentMeta"
Cohesion: 0.16
Nodes (7): DocumentMeta, resolve_document(), test_invalid_date_rejected(), test_invalid_status_rejected(), test_metadata_fields_are_copied(), test_resolve_accepts_document_meta(), test_resolve_unknown_id_is_neutral()

### Community 27 - "build.py"
Cohesion: 0.10
Nodes (7): validate_chunk_id_invariant(), __getattr__(), lcs_coverage(), _lcs_len(), _stripped_blob(), chunk_paragraphs(), normalize_vi()

### Community 28 - "LegalStructureParser"
Cohesion: 0.07
Nodes (8): is_article_intro_start(), LineClassifier, LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState, TestClassifier

### Community 30 - "json"
Cohesion: 0.20
Nodes (4): bundle_rows(), compare(), read_generation(), write_json()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 32 - "schema.py"
Cohesion: 0.25
Nodes (8): _first(), load_qa(), normalize_point(), parse_record(), QARecord, QASchemaError, write_qa(), test_parse_record_requires_references()

### Community 33 - "coverage.py"
Cohesion: 0.28
Nodes (7): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index()

### Community 35 - "test_build.py"
Cohesion: 0.18
Nodes (14): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_text(), test_build_document_ocr_required(), test_build_document_ok(), test_build_document_source_corrupt_skips_ocr() (+6 more)

### Community 36 - "build_colab_embeddings.py"
Cohesion: 0.24
Nodes (3): load_chunks(), main(), sha256_file()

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
Cohesion: 0.31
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

### Community 58 - "build_document"
Cohesion: 0.29
Nodes (5): build_document(), DocumentBuildResult, run_corpus_build(), _sha256(), test_build_document_missing_pdf()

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

### Community 67 - "audit.py"
Cohesion: 0.26
Nodes (5): audit(), audit_registry(), main(), PdfAudit, write_audit_report()

### Community 68 - "get_engine"
Cohesion: 0.13
Nodes (7): get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrUnavailable, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency()

### Community 69 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 70 - "pytest"
Cohesion: 0.15
Nodes (6): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_registry_loads_all_documents(), test_select_filters_by_id()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "hybrid"
Cohesion: 0.20
Nodes (4): bm25(), dense(), hybrid(), build_bm25_index()

### Community 79 - "run_pipeline"
Cohesion: 0.07
Nodes (17): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), load_patches(), PatchError, _git_commit() (+9 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (6): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint()

### Community 84 - "_resolve_ocr_pages"
Cohesion: 0.33
Nodes (4): _resolve_ocr_pages(), ocr_document(), _one(), test_ocr_document_selected_pages()

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 114 - "main.py"
Cohesion: 0.12
Nodes (3): main(), pipeline(), map_gold()

### Community 115 - "ocr_labels.py"
Cohesion: 0.17
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 125 - "chunk.py"
Cohesion: 0.05
Nodes (24): load_chunks(), save_chunks(), _aggregate_source_metadata(), ArticleChunker, ClauseChunker, finish_clause(), FixedSizeChunker, ParagraphChunker (+16 more)

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 642 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **60 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `classifier.py`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `extractor.py`, `study_clause_intro.py`, `BaseChunker`, `audit_pdf`, `build.py`, `LegalStructureParser`, `test_build.py`, `build_document`, `audit.py`, `pytest`, `_resolve_ocr_pages`, `test_build_fails_on_chunk_id_invariant_violation`, `.test_registry_metadata_fills_missing_fields`, `test_word.py`, `build_word`, `chunk.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `retrieval.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `TestChunkIdMetadataInvariant`, `_parser_chunk`, `study_clause_intro.py`, `run_pipeline`, `test_build_fails_on_chunk_id_invariant_violation`, `.chunk`, `.test_registry_metadata_fills_missing_fields`, `BaseChunker`, `DocumentMeta`, `build.py`, `chunk.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.14761904761904762 - nodes in this community are weakly interconnected._