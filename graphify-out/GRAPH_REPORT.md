# Graph Report - LegalRAG  (2026-12-02)

## Corpus Check
- 651 files · ~518,904 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 133 file(s) not represented in the graph (top: .jsonl 114, .pptx 5, .pkl 4)

## Summary
- 1535 nodes · 3230 edges · 125 communities (69 shown, 56 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 196 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a51f6633`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_evaluation.py
- DenseIndex
- patches.py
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
- retrieval.py
- chunk.py
- evaluate.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- BaseChunker
- audit_pdf
- compute_cer.py
- DenseIndex
- retrieval/__init__.py
- audit.py
- LegalStructureParser
- PaddleEngine
- json
- documents
- FixedSizeChunker
- coverage.py
- BaseRetriever
- test_build.py
- ArticleChunker
- base.yaml
- retrieval
- default.yaml
- retrieval
- map.py
- llm
- TestDenseIndex
- variants
- evaluate_retrieval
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
- test_pipeline.py
- get_engine
- measure_chunk_tokens.py
- DocumentMeta
- LegalLabelTesseractEngine
- cnn
- legal-rag
- VLLM
- legal_rag/pipeline.py
- parse.py
- test_ocr.py
- .parse_output
- _safe_id_part
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- ClauseChunker
- ocr_labels.py
- render_page
- test_word.py
- TestLaborCode2019Benchmarks
- build.py
- ParagraphChunker
- check_page_quality
- TestChunkIdMetadataInvariant

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 54 edges
2. `LegalAwareChunker` - 37 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `resolve_document()` - 24 edges
7. `BM25Index` - 23 edges
8. `extract_pdf_lines()` - 23 edges
9. `DenseIndex` - 22 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `build_retriever()`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/evaluation/retrieval.py
- `main()` --calls--> `load_qa()`  [INFERRED]
  scripts/run_colab_generation.py → src/legal_rag/qa/schema.py
- `main()` --uses--> `DenseIndex`  [INFERRED]
  scripts/build_colab_embeddings.py → src/legal_rag/retrieval/dense.py
- `test_indexes_and_evaluator_select_the_same_corpus()` --uses--> `DenseIndex`  [INFERRED]
  tests/unit/test_retrieval.py → src/legal_rag/retrieval/dense.py
- `TestDenseIndex` --uses--> `DenseIndex`  [INFERRED]
  tests/unit/test_retrieval.py → src/legal_rag/retrieval/dense.py

## Import Cycles
- None detected.

## Communities (125 total, 56 thin omitted)

### Community 0 - "test_evaluation.py"
Cohesion: 0.18
Nodes (18): parse_record(), QASchemaError, _chunk(), DummyRetriever, _record(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks() (+10 more)

### Community 1 - "DenseIndex"
Cohesion: 0.11
Nodes (5): bm25(), dense(), hybrid(), build_dense_index(), DenseIndex

### Community 2 - "patches.py"
Cohesion: 0.13
Nodes (14): _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches(), PatchError, _stripped_blob() (+6 more)

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.10
Nodes (8): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.12
Nodes (6): BM25Retriever, BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.15
Nodes (9): join_text(), check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), is_page_number() (+1 more)

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (13): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+5 more)

### Community 12 - "cleaner.py"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "retrieval.py"
Cohesion: 0.17
Nodes (10): _aggregate(), _dcg(), is_relevant(), _ref_matches_chunk(), _first(), normalize_article(), normalize_clause(), normalize_point() (+2 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 17 - "evaluate.py"
Cohesion: 0.06
Nodes (12): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), answer() (+4 more)

### Community 18 - "retrieve.py"
Cohesion: 0.17
Nodes (8): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), HybridRetriever, test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.16
Nodes (14): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document() (+6 more)

### Community 20 - ".chunk"
Cohesion: 0.09
Nodes (4): IdentityResolver, OperationDetector, StructureRecord, StructureRegistry

### Community 23 - "audit_pdf"
Cohesion: 0.15
Nodes (11): audit_pdf(), count_binary_corruption(), PageAudit, _blank_pdf(), _pdf_with_page_image_and_header(), test_audit_flags_corrupt_pdf(), test_audit_keeps_full_text_layer_page(), test_audit_missing_pdf() (+3 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.12
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - "DenseIndex"
Cohesion: 0.23
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "retrieval/__init__.py"
Cohesion: 0.16
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 27 - "audit.py"
Cohesion: 0.15
Nodes (5): audit(), main(), PdfAudit, write_audit_report(), __getattr__()

### Community 28 - "LegalStructureParser"
Cohesion: 0.07
Nodes (8): is_article_intro_start(), LineClassifier, LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState, TestClassifier

### Community 30 - "json"
Cohesion: 0.11
Nodes (11): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), load_chunks() (+3 more)

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 33 - "coverage.py"
Cohesion: 0.22
Nodes (10): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), load_qa() (+2 more)

### Community 34 - "BaseRetriever"
Cohesion: 0.10
Nodes (3): BaseRetriever, Reranker, run_reranker()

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

### Community 41 - "map.py"
Cohesion: 0.30
Nodes (8): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping()

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "evaluate_retrieval"
Cohesion: 0.20
Nodes (7): build_retriever(), DenseRetriever, evaluate_retrieval(), HybridEvaluatorRetriever, QueryResult, retrieval_eval_report(), Retriever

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
Cohesion: 0.20
Nodes (7): build_document(), DocumentBuildResult, _make_chunker(), run_corpus_build(), _sha256(), validate_chunk_id_invariant(), test_validate_chunk_id_invariant_skips_appendix()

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

### Community 68 - "get_engine"
Cohesion: 0.14
Nodes (7): _resolve_ocr_pages(), EasyOcrEngine, get_engine(), _normalize_lang(), OcrUnavailable, test_get_engine_missing_dependency(), test_get_engine_unknown()

### Community 69 - "measure_chunk_tokens.py"
Cohesion: 0.29
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 70 - "DocumentMeta"
Cohesion: 0.09
Nodes (14): audit_registry(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected() (+6 more)

### Community 71 - "LegalLabelTesseractEngine"
Cohesion: 0.28
Nodes (3): LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "legal_rag/pipeline.py"
Cohesion: 0.31
Nodes (3): _git_commit(), run_pipeline(), _sha256()

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 84 - "_safe_id_part"
Cohesion: 0.33
Nodes (3): make_chunk(), _safe_id_part(), TestSafeIdPart

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 115 - "ocr_labels.py"
Cohesion: 0.16
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 122 - "build.py"
Cohesion: 0.39
Nodes (4): _git_commit(), build_word(), chunk_paragraphs(), _extract()

### Community 125 - "ParagraphChunker"
Cohesion: 0.23
Nodes (5): _aggregate_source_metadata(), finish_clause(), ParagraphChunker, _source_reference(), TestParagraphChunker

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 636 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `classifier.py`, `ArticleChunker`, `get_engine`, `build.py`, `LegalAwareChunker`, `parse_legal_structure`, `test_build.py`, `extractor.py`, `_parser_chunk`, `ClauseChunker`, `.chunk`, `_safe_id_part`, `test_word.py`, `audit_pdf`, `build_document`, `LegalStructureParser`, `ParagraphChunker`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 29 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.11375661375661375 - nodes in this community are weakly interconnected._
- **Why does `DenseIndex` connect `DenseIndex` to `BaseRetriever`, `BM25Index`, `TestDenseIndex`, `retrieval.py`, `retrieve.py`, `DenseIndex`, `json`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `patches.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13054187192118227 - nodes in this community are weakly interconnected._
- **Why does `LegalStructureParser` connect `LegalStructureParser` to `classifier.py`, `parse_legal_structure`, `DocumentMeta`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._