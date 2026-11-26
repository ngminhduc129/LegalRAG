# Graph Report - LegalRAG  (2026-11-26)

## Corpus Check
- 637 files · ~515,914 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 124 file(s) not represented in the graph (top: .jsonl 114, .ipynb 3, (none) 2)

## Summary
- 1470 nodes · 3095 edges · 120 communities (60 shown, 60 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 202 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1b08d27`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- json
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
- pathlib
- retrieve.py
- ocr_page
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
- build.py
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
- build_dense_index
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
- TesseractEngine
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
- EasyOcrEngine
- ocr.py
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- chunking/__init__.py
- validate_chunks
- ._collect_structure_title
- compare_paddle.py
- extract_pdf_lines
- render_page
- postprocess_lines
- ValidationReport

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
- `test_word_build_preserves_locators_lists_and_input()` --calls--> `DocumentMeta`  [INFERRED]
  tests/unit/test_word.py → src/legal_rag/corpus/registry.py
- `test_failed_extraction_does_not_publish_partial_run()` --calls--> `DocumentMeta`  [INFERRED]
  tests/unit/test_word.py → src/legal_rag/corpus/registry.py
- `test_build_fails_on_chunk_id_invariant_violation()` --uses--> `ParseResult`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/parsing/parser.py
- `_document()` --uses--> `DocumentMeta`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/registry.py
- `test_build_document_missing_pdf()` --uses--> `DocumentMeta`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/registry.py

## Import Cycles
- None detected.

## Communities (120 total, 60 thin omitted)

### Community 0 - "json"
Cohesion: 0.06
Nodes (48): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+40 more)

### Community 1 - "LegalStructureParser"
Cohesion: 0.14
Nodes (5): LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 2 - "patches.py"
Cohesion: 0.06
Nodes (19): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+11 more)

### Community 3 - "classifier.py"
Cohesion: 0.07
Nodes (18): _page_lines(), extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount() (+10 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.09
Nodes (9): clean_line(), strip_heading_noise(), is_ref_like_title(), parse_legal_structure(), ParseResult, _parse(), TestEdgeCases, TestParser (+1 more)

### Community 6 - "re"
Cohesion: 0.23
Nodes (8): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, ValidationIssue

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): ClauseChunker, _parser_chunk(), TestBaselineChunkerCorpusMetadata

### Community 9 - "BM25Index"
Cohesion: 0.12
Nodes (6): BM25Retriever, BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.17
Nodes (5): check_pdf_page_quality(), main(), parse_corpus(), save_corpus(), __getattr__()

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

### Community 16 - "DenseIndex"
Cohesion: 0.12
Nodes (7): build_retriever(), _dcg(), DenseRetriever, HybridEvaluatorRetriever, retrieval_eval_report(), DenseIndex, HybridRetriever

### Community 17 - "pathlib"
Cohesion: 0.08
Nodes (8): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), main(), pipeline(), map_gold()

### Community 18 - "retrieve.py"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.21
Nodes (10): _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page(), OcrEngine (+2 more)

### Community 20 - ".chunk"
Cohesion: 0.16
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "audit_pdf"
Cohesion: 0.09
Nodes (18): audit(), build(), build_docx(), audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit (+10 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.13
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - "pathlib"
Cohesion: 0.20
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "rrf_fusion"
Cohesion: 0.16
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 28 - "build.py"
Cohesion: 0.16
Nodes (9): build_document(), DocumentBuildResult, _resolve_ocr_pages(), run_corpus_build(), _sha256(), get_engine(), OcrUnavailable, test_build_document_missing_pdf() (+1 more)

### Community 30 - "build_colab_embeddings.py"
Cohesion: 0.27
Nodes (3): load_chunks(), main(), sha256_file()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 32 - "FixedSizeChunker"
Cohesion: 0.16
Nodes (4): _aggregate_source_metadata(), finish_clause(), _source_reference(), TestFixedSizeChunker

### Community 33 - "build.py"
Cohesion: 0.15
Nodes (8): _git_commit(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract(), _git_commit(), run_pipeline(), _sha256()

### Community 35 - "test_build.py"
Cohesion: 0.14
Nodes (16): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_ocr_required(), test_build_document_ok() (+8 more)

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

### Community 45 - "build_dense_index"
Cohesion: 0.19
Nodes (4): bm25(), dense(), hybrid(), build_dense_index()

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

### Community 69 - "json"
Cohesion: 0.35
Nodes (7): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of()

### Community 70 - "DocumentMeta"
Cohesion: 0.10
Nodes (9): FixedSizeChunker, join_text(), LegalAwareChunker, make_chunk(), _make_chunker(), DocumentMeta, resolve_document(), TestLegalAwareChunker (+1 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 79 - "measure_chunk_tokens.py"
Cohesion: 0.29
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 81 - "test_ocr.py"
Cohesion: 0.16
Nodes (8): FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 84 - "ocr.py"
Cohesion: 0.18
Nodes (5): _atomic_write_json(), _normalize_lang(), ocr_document(), _one(), pdf_fingerprint()

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

## Knowledge Gaps
- **2 isolated node(s):** `legal-rag`, `LLM_benchmark`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 609 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **60 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `build.py`, `LegalStructureParser`, `classifier.py`, `ArticleChunker`, `parse_legal_structure`, `test_build.py`, `patches.py`, `_parser_chunk`, `extractor.py`, `registry.py`, `audit_pdf`, `Any`, `build.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `legal-rag`, `LLM_benchmark` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.06060606060606061 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `DocumentMeta` to `build.py`, `test_build.py`, `LegalAwareChunker`, `TestChunkIdMetadataInvariant`, `chunk.py`, `chunking/__init__.py`, `.chunk`, `.chunk_from_pdf`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `LegalAwareChunker` (e.g. with `IdentityResolver` and `StructureRegistry`) actually correct?**
  _`LegalAwareChunker` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `LegalStructureParser` be split into smaller, more focused modules?**
  _Cohesion score 0.14035087719298245 - nodes in this community are weakly interconnected._