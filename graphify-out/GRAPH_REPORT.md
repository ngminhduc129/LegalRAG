# Graph Report - LegalRAG  (2026-11-27)

## Corpus Check
- 639 files · ~516,344 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 124 file(s) not represented in the graph (top: .jsonl 114, .ipynb 3, (none) 2)

## Summary
- 1484 nodes · 3126 edges · 125 communities (67 shown, 58 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 205 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `12107254`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_evaluation.py
- LegalStructureParser
- patches.py
- classifier.py
- config.py
- parse_legal_structure
- re
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- retrieval/__init__.py
- registry.py
- base.yml
- cleaner.py
- chunk.py
- DenseIndex
- corpus.py
- retrieve.py
- ocr.py
- .chunk
- Metrics
- ClauseChunker
- audit_pdf
- compute_cer.py
- pathlib
- rrf_fusion
- Any
- build.py
- PaddleEngine
- build_colab_embeddings.py
- documents
- FixedSizeChunker
- word.py
- BaseRetriever
- test_build.py
- ArticleChunker
- base.yaml
- retrieval
- default.yaml
- retrieval
- generate.py
- llm
- TestDenseIndex
- variants
- retrieval.py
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
- .chunk_from_pdf
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- _safe_id_part
- LegalLabelTesseractEngine
- json
- DocumentMeta
- LineClassifier
- cnn
- legal-rag
- VLLM
- TestChunkIdMetadataInvariant
- measure_chunk_tokens.py
- check_page_quality
- test_ocr.py
- .parse_output
- get_engine
- map.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- schema.py
- evaluate.py
- coverage.py
- ParserState
- ocr_labels.py
- render_page
- build_docx
- test_word.py
- TestLaborCode2019Benchmarks
- qa.py

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 54 edges
2. `LegalAwareChunker` - 37 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `BM25Index` - 24 edges
7. `resolve_document()` - 24 edges
8. `extract_pdf_lines()` - 24 edges
9. `DenseIndex` - 23 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `run_vietocr_on_images()` --uses--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `test_load_qa_rejects_duplicate_ids()` --uses--> `QASchemaError`  [INFERRED]
  tests/unit/test_evaluation.py → src/legal_rag/qa/schema.py
- `test_parse_record_requires_references()` --uses--> `QASchemaError`  [INFERRED]
  tests/unit/test_evaluation.py → src/legal_rag/qa/schema.py
- `test_is_relevant_clause_level()` --uses--> `RelevantRef`  [INFERRED]
  tests/unit/test_evaluation.py → src/legal_rag/qa/schema.py
- `test_run_corpus_build_refuses_existing_run()` --uses--> `DocumentRegistry`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/registry.py

## Import Cycles
- None detected.

## Communities (125 total, 58 thin omitted)

### Community 0 - "test_evaluation.py"
Cohesion: 0.20
Nodes (18): parse_record(), _chunk(), DummyRetriever, _record(), test_cli_evaluation_preserves_each_run(), test_coverage_finds_missing_article(), test_coverage_ignores_appendix_chunks(), test_coverage_report_roundtrip() (+10 more)

### Community 1 - "LegalStructureParser"
Cohesion: 0.16
Nodes (5): is_article_intro_start(), LineInfo, join_text(), LegalStructureParser, make_chunk()

### Community 2 - "patches.py"
Cohesion: 0.07
Nodes (18): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+10 more)

### Community 3 - "classifier.py"
Cohesion: 0.10
Nodes (16): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+8 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.09
Nodes (9): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), ParseResult, _parse(), TestEdgeCases, TestParser (+1 more)

### Community 6 - "re"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.11
Nodes (8): bm25(), dense(), hybrid(), bm25(), BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.11
Nodes (10): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), __getattr__(), _git_commit() (+2 more)

### Community 12 - "registry.py"
Cohesion: 0.11
Nodes (10): _cached_registry(), DocumentRegistry, load_registry(), RegistryError, test_invalid_date_rejected(), test_invalid_status_rejected(), test_metadata_fields_are_copied(), test_registry_loads_all_documents() (+2 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "cleaner.py"
Cohesion: 0.13
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 18 - "retrieve.py"
Cohesion: 0.13
Nodes (8): dense(), _display_results(), hybrid(), rerank(), _validity_label(), HybridRetriever, run_hybrid_retrieval(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr.py"
Cohesion: 0.19
Nodes (11): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page() (+3 more)

### Community 20 - ".chunk"
Cohesion: 0.15
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 22 - "ClauseChunker"
Cohesion: 0.26
Nodes (3): ClauseChunker, finish_clause(), TestClauseChunker

### Community 23 - "audit_pdf"
Cohesion: 0.14
Nodes (15): audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit, PdfAudit, write_audit_report(), _blank_pdf() (+7 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.14
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - "pathlib"
Cohesion: 0.21
Nodes (5): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index()

### Community 26 - "rrf_fusion"
Cohesion: 0.15
Nodes (4): rrf_fusion(), weighted_fusion(), test_indexes_and_evaluator_select_the_same_corpus(), TestHybridFusion

### Community 28 - "build.py"
Cohesion: 0.16
Nodes (9): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), ocr_document(), _one() (+1 more)

### Community 30 - "build_colab_embeddings.py"
Cohesion: 0.19
Nodes (4): load_chunks(), main(), sha256_file(), main()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 33 - "word.py"
Cohesion: 0.24
Nodes (6): _git_commit(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract(), test_validate_chunk_id_invariant_skips_appendix()

### Community 35 - "test_build.py"
Cohesion: 0.15
Nodes (16): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+8 more)

### Community 36 - "ArticleChunker"
Cohesion: 0.16
Nodes (5): _aggregate_source_metadata(), ArticleChunker, join_text(), _source_reference(), TestArticleChunker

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

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "retrieval.py"
Cohesion: 0.16
Nodes (11): _aggregate(), BM25Retriever, build_retriever(), _dcg(), evaluate_retrieval(), HybridEvaluatorRetriever, is_relevant(), QueryResult (+3 more)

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

### Community 68 - "LegalLabelTesseractEngine"
Cohesion: 0.25
Nodes (3): LegalLabelTesseractEngine, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache()

### Community 69 - "json"
Cohesion: 0.24
Nodes (7): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of()

### Community 70 - "DocumentMeta"
Cohesion: 0.23
Nodes (4): make_chunk(), DocumentMeta, resolve_document(), test_resolve_accepts_document_meta()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 79 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "get_engine"
Cohesion: 0.16
Nodes (6): EasyOcrEngine, get_engine(), _normalize_lang(), OcrUnavailable, test_get_engine_missing_dependency(), test_get_engine_unknown()

### Community 84 - "map.py"
Cohesion: 0.23
Nodes (11): _chunk_key(), load_chunks(), map_gold_to_chunks(), map_report(), MappedQuestion, mapping_summary(), _ref_key(), write_mapping() (+3 more)

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 111 - "schema.py"
Cohesion: 0.18
Nodes (5): _first(), normalize_article(), normalize_point(), QASchemaError, RelevantRef

### Community 112 - "evaluate.py"
Cohesion: 0.20
Nodes (5): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval()

### Community 113 - "coverage.py"
Cohesion: 0.26
Nodes (8): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), normalize_clause()

### Community 115 - "ocr_labels.py"
Cohesion: 0.31
Nodes (3): _fold(), recover_label(), test_recover_label()

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 117 - "build_docx"
Cohesion: 0.32
Nodes (3): audit(), build(), build_docx()

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 612 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `word.py`, `LegalStructureParser`, `classifier.py`, `ArticleChunker`, `parse_legal_structure`, `test_build.py`, `LegalAwareChunker`, `_parser_chunk`, `extractor.py`, `registry.py`, `ClauseChunker`, `audit_pdf`, `test_word.py`, `Any`, `build.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `patches.py` be split into smaller, more focused modules?**
  _Cohesion score 0.070578231292517 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `word.py`, `test_build.py`, `ArticleChunker`, `DocumentMeta`, `_parser_chunk`, `extractor.py`, `TestChunkIdMetadataInvariant`, `chunk.py`, `.chunk`, `.chunk_from_pdf`, `Any`, `build.py`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `LegalAwareChunker` (e.g. with `IdentityResolver` and `StructureRegistry`) actually correct?**
  _`LegalAwareChunker` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09851551956815115 - nodes in this community are weakly interconnected._