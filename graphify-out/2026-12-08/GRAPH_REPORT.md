# Graph Report - LegalRAG  (2026-12-08)

## Corpus Check
- 665 files · ~561,629 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 183 file(s) not represented in the graph (top: .jsonl 162, .pkl 5, .pptx 5)

## Summary
- 1601 nodes · 3454 edges · 132 communities (71 shown, 61 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 209 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e3766562`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- DocumentMeta
- DenseIndex
- LineClassifier
- classifier.py
- config.py
- parse_legal_structure
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- audit_pdf
- prompt.py
- ocr_labels.py
- base.yml
- study_clause_intro.py
- hashlib
- cleaner.py
- pathlib
- dense
- ocr_page
- .chunk
- Metrics
- BaseChunker
- argparse
- compute_cer.py
- bm25.py
- ParserState
- extractor.py
- LegalStructureParser
- PaddleEngine
- render_page
- documents
- build_document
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
- get_engine
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- audit.py
- test_evaluation.py
- test_word.py
- measure_chunk_tokens.py
- registry.py
- cnn
- legal-rag
- VLLM
- hybrid
- run_pipeline
- ClauseChunker
- test_ocr.py
- .parse_output
- audit_dev_pipeline.py
- test_retrieval.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- get_engine
- hashlib
- map_gold
- corpus/__init__.py
- main
- retrieval/__init__.py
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
9. `DenseIndex` - 22 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `is_relevant()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/evaluation/retrieval.py
- `prepare()` --calls--> `evaluate_retrieval()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/evaluation/retrieval.py
- `main()` --calls--> `build_retriever()`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/evaluation/retrieval.py
- `prepare()` --calls--> `load_qa()`  [INFERRED]
  scripts/compare_dev_hybrid.py → src/legal_rag/qa/schema.py
- `main()` --calls--> `load_qa()`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/qa/schema.py

## Import Cycles
- None detected.

## Communities (132 total, 61 thin omitted)

### Community 0 - "DocumentMeta"
Cohesion: 0.18
Nodes (4): DocumentMeta, resolve_document(), test_metadata_fields_are_copied(), test_resolve_accepts_document_meta()

### Community 1 - "DenseIndex"
Cohesion: 0.13
Nodes (5): HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 3 - "classifier.py"
Cohesion: 0.10
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.09
Nodes (9): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), ParseResult, _parse(), TestEdgeCases, TestParser (+1 more)

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 7 - "LegalAwareChunker"
Cohesion: 0.12
Nodes (3): LegalAwareChunker, _make_chunker(), TestStructureIdentity

### Community 9 - "BM25Index"
Cohesion: 0.15
Nodes (5): bm25(), BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "audit_pdf"
Cohesion: 0.16
Nodes (12): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+4 more)

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (12): GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired(), _chunk() (+4 more)

### Community 12 - "ocr_labels.py"
Cohesion: 0.16
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.15
Nodes (16): bundle_rows(), compare(), prepare(), RankedDev, read_generation(), apply_repair(), collect_new_chunks(), compact() (+8 more)

### Community 15 - "hashlib"
Cohesion: 0.30
Nodes (8): _git_commit(), build_word(), chunk_paragraphs(), _extract(), build_word_registry(), _digest(), _save(), _segments()

### Community 16 - "cleaner.py"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 17 - "pathlib"
Cohesion: 0.09
Nodes (8): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), pipeline()

### Community 18 - "dense"
Cohesion: 0.29
Nodes (4): dense(), _display_results(), hybrid(), rerank()

### Community 19 - "ocr_page"
Cohesion: 0.14
Nodes (15): _resolve_ocr_pages(), _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages() (+7 more)

### Community 20 - ".chunk"
Cohesion: 0.15
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 22 - "BaseChunker"
Cohesion: 0.11
Nodes (5): BaseChunker, join_text(), make_chunk(), _safe_id_part(), TestSafeIdPart

### Community 23 - "argparse"
Cohesion: 0.16
Nodes (4): agreement(), combine(), read(), main()

### Community 24 - "compute_cer.py"
Cohesion: 0.13
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - "bm25.py"
Cohesion: 0.12
Nodes (6): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index(), DenseIndex

### Community 27 - "extractor.py"
Cohesion: 0.14
Nodes (10): check_page_quality(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), _git_commit() (+2 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.16
Nodes (5): is_article_intro_start(), LineInfo, join_text(), LegalStructureParser, make_chunk()

### Community 30 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 31 - "documents"
Cohesion: 0.12
Nodes (16): documents, doc_type, document_id, document_name, document_number, docx, docx_layout, effective_from (+8 more)

### Community 32 - "build_document"
Cohesion: 0.20
Nodes (7): build_document(), DocumentBuildResult, run_corpus_build(), _sha256(), validate_chunk_id_invariant(), test_build_document_missing_pdf(), test_validate_chunk_id_invariant_skips_appendix()

### Community 33 - "Any"
Cohesion: 0.18
Nodes (4): _aggregate_source_metadata(), ParagraphChunker, _source_reference(), TestParagraphChunker

### Community 35 - "test_build.py"
Cohesion: 0.16
Nodes (15): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_ocr_required(), test_build_document_ok() (+7 more)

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
Nodes (11): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), build() (+3 more)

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

### Community 58 - "get_engine"
Cohesion: 0.15
Nodes (6): EasyOcrEngine, get_engine(), _normalize_lang(), OcrUnavailable, test_get_engine_missing_dependency(), test_get_engine_unknown()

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
Cohesion: 0.29
Nodes (5): audit(), audit_registry(), main(), PdfAudit, write_audit_report()

### Community 68 - "test_evaluation.py"
Cohesion: 0.05
Nodes (55): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+47 more)

### Community 69 - "test_word.py"
Cohesion: 0.25
Nodes (4): test_failed_extraction_does_not_publish_partial_run(), test_registry_continues_clause_across_word_files(), test_word_build_preserves_locators_lists_and_input(), extract()

### Community 70 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 71 - "registry.py"
Cohesion: 0.13
Nodes (9): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_invalid_date_rejected(), test_invalid_status_rejected(), test_registry_loads_all_documents(), test_resolve_unknown_id_is_neutral() (+1 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "hybrid"
Cohesion: 0.32
Nodes (3): bm25(), dense(), hybrid()

### Community 79 - "run_pipeline"
Cohesion: 0.07
Nodes (18): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+10 more)

### Community 80 - "ClauseChunker"
Cohesion: 0.15
Nodes (5): ClauseChunker, finish_clause(), _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestClauseChunker

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "audit_dev_pipeline.py"
Cohesion: 0.29
Nodes (8): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), read_jsonl()

### Community 84 - "test_retrieval.py"
Cohesion: 0.29
Nodes (3): _validity_label(), test_indexes_and_evaluator_select_the_same_corpus(), test_result_validity_uses_metadata_and_as_of_date()

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "get_engine"
Cohesion: 0.24
Nodes (3): LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache()

### Community 112 - "hashlib"
Cohesion: 0.16
Nodes (5): load_chunks(), main(), sha256_file(), main(), levenshtein()

### Community 125 - "chunk.py"
Cohesion: 0.11
Nodes (14): load_chunks(), save_chunks(), ArticleChunker, save_csv(), save_jsonl(), all_baselines(), article(), clause() (+6 more)

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 653 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **61 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `classifier.py`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `audit_pdf`, `study_clause_intro.py`, `hashlib`, `ocr_page`, `BaseChunker`, `extractor.py`, `LegalStructureParser`, `build_document`, `Any`, `test_build.py`, `FixedSizeChunker`, `audit.py`, `test_word.py`, `registry.py`, `ClauseChunker`, `chunk.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.13405797101449277 - nodes in this community are weakly interconnected._
- **Why does `LegalStructureParser` connect `LegalStructureParser` to `DocumentMeta`, `LineClassifier`, `classifier.py`, `parse_legal_structure`, `._has_distribution_list`, `ParserState`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09851551956815115 - nodes in this community are weakly interconnected._