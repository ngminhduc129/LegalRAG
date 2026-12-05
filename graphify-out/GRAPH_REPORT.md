# Graph Report - LegalRAG  (2026-12-05)

## Corpus Check
- 653 files · ~520,410 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 134 file(s) not represented in the graph (top: .jsonl 115, .pptx 5, .pkl 4)

## Summary
- 1552 nodes · 3288 edges · 130 communities (65 shown, 65 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 200 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `42a914b1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- retrieval.py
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
- study_clause_intro.py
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
- DocumentMeta
- pathlib
- LegalStructureParser
- PaddleEngine
- compare_paddle.py
- documents
- FixedSizeChunker
- LineClassifier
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
- test_pipeline.py
- get_engine
- measure_chunk_tokens.py
- pytest
- apply_page_patches
- cnn
- legal-rag
- VLLM
- hybrid
- parse.py
- Reranker
- test_ocr.py
- .parse_output
- test_retrieval.py
- _safe_id_part
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- EasyOcrEngine
- postprocess_lines
- ClauseChunker
- map_gold
- ocr_labels.py
- render_page
- test_word.py
- TestLaborCode2019Benchmarks
- build.py
- ParagraphChunker
- check_page_quality
- LegalAwareChunker

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 55 edges
2. `LegalAwareChunker` - 38 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `resolve_document()` - 24 edges
7. `BM25Index` - 23 edges
8. `extract_pdf_lines()` - 23 edges
9. `DenseIndex` - 22 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `collect_new_chunks()` --calls--> `LegalAwareChunker`  [INFERRED]
  scripts/study_clause_intro.py → src/legal_rag/chunking/legal_aware.py
- `collect_new_chunks()` --calls--> `parse_corpus()`  [INFERRED]
  scripts/study_clause_intro.py → src/legal_rag/corpus/extractor.py
- `collect_new_chunks()` --calls--> `DocumentMeta`  [INFERRED]
  scripts/study_clause_intro.py → src/legal_rag/corpus/registry.py
- `prepare()` --calls--> `fingerprint()`  [INFERRED]
  scripts/study_clause_intro.py → src/legal_rag/retrieval/chunks.py
- `main()` --uses--> `DenseIndex`  [INFERRED]
  scripts/build_colab_embeddings.py → src/legal_rag/retrieval/dense.py

## Import Cycles
- None detected.

## Communities (130 total, 65 thin omitted)

### Community 0 - "retrieval.py"
Cohesion: 0.05
Nodes (54): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+46 more)

### Community 1 - "DenseIndex"
Cohesion: 0.08
Nodes (7): build_dense_index(), DenseIndex, HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 2 - "patches.py"
Cohesion: 0.20
Nodes (6): _apply_one(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), PatchError, _stripped_blob()

### Community 3 - "classifier.py"
Cohesion: 0.07
Nodes (17): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount(), is_noise_line() (+9 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.12
Nodes (6): clean_line(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 9 - "BM25Index"
Cohesion: 0.16
Nodes (4): BM25Index, build_bm25_index(), tokenize_vietnamese(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.11
Nodes (11): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), is_page_number(), ParseResult (+3 more)

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (13): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+5 more)

### Community 12 - "cleaner.py"
Cohesion: 0.12
Nodes (9): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+1 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.26
Nodes (12): apply_repair(), collect_new_chunks(), compact(), missing_context(), nfc(), passage(), prepare(), rank() (+4 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 17 - "evaluate.py"
Cohesion: 0.09
Nodes (9): build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), main() (+1 more)

### Community 18 - "retrieve.py"
Cohesion: 0.26
Nodes (5): bm25(), dense(), _display_results(), hybrid(), rerank()

### Community 19 - "ocr_page"
Cohesion: 0.14
Nodes (14): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document() (+6 more)

### Community 20 - ".chunk"
Cohesion: 0.10
Nodes (4): IdentityResolver, OperationDetector, StructureRecord, StructureRegistry

### Community 23 - "audit_pdf"
Cohesion: 0.12
Nodes (16): audit(), audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit, PdfAudit, write_audit_report() (+8 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.13
Nodes (8): apply_pkg_resources_shim(), cer(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images(), segment_lines()

### Community 25 - "DenseIndex"
Cohesion: 0.32
Nodes (4): fingerprint(), load_chunks(), save_index(), validate_index()

### Community 26 - "DocumentMeta"
Cohesion: 0.18
Nodes (5): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, resolve_document()

### Community 28 - "LegalStructureParser"
Cohesion: 0.11
Nodes (6): is_article_intro_start(), LineInfo, join_text(), LegalStructureParser, make_chunk(), ParserState

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 35 - "test_build.py"
Cohesion: 0.15
Nodes (16): _audit(), _document(), _lines(), _pdf_with_empty_page(), _pdf_with_garbage_page(), _pdf_with_text(), test_build_document_missing_pdf(), test_build_document_ocr_required() (+8 more)

### Community 36 - "build_colab_embeddings.py"
Cohesion: 0.29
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
Cohesion: 0.35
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
Cohesion: 0.24
Nodes (6): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256()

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

### Community 68 - "get_engine"
Cohesion: 0.13
Nodes (8): get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrUnavailable, TesseractEngine, test_legal_engine_uses_recovery_and_separate_cache(), test_get_engine_missing_dependency(), test_get_engine_unknown()

### Community 69 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 70 - "pytest"
Cohesion: 0.13
Nodes (9): load_registry(), RegistryError, test_invalid_date_rejected(), test_invalid_status_rejected(), test_metadata_fields_are_copied(), test_registry_loads_all_documents(), test_resolve_accepts_document_meta(), test_resolve_unknown_id_is_neutral() (+1 more)

### Community 71 - "apply_page_patches"
Cohesion: 0.42
Nodes (6): apply_page_patches(), _line(), test_bad_anchor_raises(), test_missing_page_raises(), test_page86_patch_matches_ocr_evidence(), test_replace_page_between_anchors()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "hybrid"
Cohesion: 0.32
Nodes (3): bm25(), dense(), hybrid()

### Community 79 - "parse.py"
Cohesion: 0.21
Nodes (4): lines(), pdf(), load_patches(), test_load_patches_directory_filters_document()

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 83 - "test_retrieval.py"
Cohesion: 0.29
Nodes (3): _validity_label(), test_indexes_and_evaluator_select_the_same_corpus(), test_result_validity_uses_metadata_and_as_of_date()

### Community 113 - "ClauseChunker"
Cohesion: 0.16
Nodes (5): ClauseChunker, finish_clause(), _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestClauseChunker

### Community 115 - "ocr_labels.py"
Cohesion: 0.18
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 122 - "build.py"
Cohesion: 0.19
Nodes (7): _git_commit(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract(), normalize_vi(), test_validate_chunk_id_invariant_skips_appendix()

### Community 125 - "ParagraphChunker"
Cohesion: 0.13
Nodes (6): _aggregate_source_metadata(), ArticleChunker, ParagraphChunker, _source_reference(), TestArticleChunker, TestParagraphChunker

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 638 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `LegalAwareChunker`, `classifier.py`, `test_build.py`, `parse_legal_structure`, `pytest`, `build.py`, `_parser_chunk`, `extractor.py`, `study_clause_intro.py`, `ClauseChunker`, `BaseChunker`, `audit_pdf`, `test_word.py`, `build_document`, `pathlib`, `LegalStructureParser`, `ParagraphChunker`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `retrieval.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05207920792079208 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `test_build.py`, `build_document`, `build.py`, `LegalAwareChunker`, `_parser_chunk`, `extractor.py`, `study_clause_intro.py`, `chunk.py`, `.chunk`, `BaseChunker`, `DocumentMeta`, `ParagraphChunker`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `DenseIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.08414634146341464 - nodes in this community are weakly interconnected._