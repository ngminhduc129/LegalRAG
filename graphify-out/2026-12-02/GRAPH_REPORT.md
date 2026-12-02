# Graph Report - LegalRAG  (2026-11-30)

## Corpus Check
- 639 files · ~516,834 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 124 file(s) not represented in the graph (top: .jsonl 114, .ipynb 3, (none) 2)

## Summary
- 1497 nodes · 3149 edges · 116 communities (58 shown, 58 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 201 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `63f51247`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- json
- DenseIndex
- patches.py
- classifier.py
- config.py
- parse_legal_structure
- chunking/__init__.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- retrieval/__init__.py
- index.py
- base.yml
- _parse
- chunk.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- BaseChunker
- audit_pdf
- build_colab_embeddings.py
- DenseIndex
- retrieval/__init__.py
- LegalStructureParser
- PaddleEngine
- documents
- FixedSizeChunker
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
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- test_pipeline.py
- LegalLabelTesseractEngine
- DocumentMeta
- cnn
- legal-rag
- VLLM
- test_ocr.py
- .parse_output
- EasyOcrEngine
- pathlib
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- evaluate.py
- ClauseChunker
- ocr_labels.py
- render_page
- test_word.py
- TestLaborCode2019Benchmarks
- build.py
- ParagraphChunker
- check_page_quality
- TestChunkIdMetadataInvariant
- test_chunking.py

## God Nodes (most connected - your core abstractions)
1. `DocumentMeta` - 54 edges
2. `LegalAwareChunker` - 37 edges
3. `LegalStructureParser` - 35 edges
4. `parse_legal_structure()` - 26 edges
5. `build_document()` - 26 edges
6. `BM25Index` - 24 edges
7. `resolve_document()` - 24 edges
8. `extract_pdf_lines()` - 23 edges
9. `DenseIndex` - 23 edges
10. `FixedSizeChunker` - 22 edges

## Surprising Connections (you probably didn't know these)
- `run_vietocr_on_images()` --calls--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `ClauseChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `_audit()` --uses--> `PdfAudit`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/audit.py
- `test_run_corpus_build_refuses_existing_run()` --uses--> `DocumentRegistry`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/registry.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `ParagraphChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py

## Import Cycles
- None detected.

## Communities (116 total, 58 thin omitted)

### Community 0 - "json"
Cohesion: 0.07
Nodes (42): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _chunk_key() (+34 more)

### Community 2 - "patches.py"
Cohesion: 0.10
Nodes (16): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+8 more)

### Community 3 - "classifier.py"
Cohesion: 0.09
Nodes (18): clean_line(), extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_legal_reference_continuation(), is_likely_legal_reference_in_content(), is_likely_money_amount() (+10 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.17
Nodes (3): parse_legal_structure(), TestEdgeCases, TestSignatureAndAppendix

### Community 6 - "chunking/__init__.py"
Cohesion: 0.06
Nodes (21): clean_chunk(), clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote() (+13 more)

### Community 8 - "_parser_chunk"
Cohesion: 0.08
Nodes (3): _parser_chunk(), TestBaselineChunkerCorpusMetadata, TestLegalAwareChunker

### Community 9 - "BM25Index"
Cohesion: 0.12
Nodes (6): BM25Retriever, BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.14
Nodes (8): check_pdf_page_quality(), extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), __getattr__(), ParseResult

### Community 11 - "retrieval/__init__.py"
Cohesion: 0.14
Nodes (6): build_text(), load_config_model(), main(), percentile(), Reranker, run_reranker()

### Community 12 - "index.py"
Cohesion: 0.29
Nodes (3): bm25(), dense(), hybrid()

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 15 - "chunk.py"
Cohesion: 0.16
Nodes (12): load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause(), clean() (+4 more)

### Community 18 - "retrieve.py"
Cohesion: 0.22
Nodes (7): bm25(), dense(), _display_results(), hybrid(), rerank(), _validity_label(), test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.14
Nodes (14): _atomic_write_json(), _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_document() (+6 more)

### Community 20 - ".chunk"
Cohesion: 0.14
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "audit_pdf"
Cohesion: 0.09
Nodes (18): audit(), build(), build_docx(), audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit (+10 more)

### Community 24 - "build_colab_embeddings.py"
Cohesion: 0.06
Nodes (20): extract_refs(), leaves(), main(), map_doc(), pick(), read_jsonl(), task_of(), load_chunks() (+12 more)

### Community 25 - "DenseIndex"
Cohesion: 0.17
Nodes (5): fingerprint(), load_chunks(), save_index(), validate_index(), build_dense_index()

### Community 26 - "retrieval/__init__.py"
Cohesion: 0.12
Nodes (6): HybridEvaluatorRetriever, HybridRetriever, rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 28 - "LegalStructureParser"
Cohesion: 0.06
Nodes (10): is_article_intro_start(), is_noise_line(), LineClassifier, LineInfo, is_ref_like_title(), join_text(), LegalStructureParser, make_chunk() (+2 more)

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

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

### Community 42 - "llm"
Cohesion: 0.22
Nodes (8): citation_format, llm, max_tokens, model, temperature, prompt, system, template

### Community 44 - "variants"
Cohesion: 0.25
Nodes (7): document_id, enabled, variants, chunk_size, name, output_dir, overlap

### Community 45 - "retrieval.py"
Cohesion: 0.23
Nodes (9): _aggregate(), build_retriever(), _dcg(), DenseRetriever, evaluate_retrieval(), is_relevant(), QueryResult, _ref_matches_chunk() (+1 more)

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

### Community 68 - "LegalLabelTesseractEngine"
Cohesion: 0.10
Nodes (11): _resolve_ocr_pages(), run_corpus_build(), _sha256(), get_engine(), LegalLabelTesseractEngine, _normalize_lang(), OcrUnavailable, TesseractEngine (+3 more)

### Community 70 - "DocumentMeta"
Cohesion: 0.08
Nodes (14): make_chunk(), _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected() (+6 more)

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 81 - "test_ocr.py"
Cohesion: 0.17
Nodes (7): FakeEngine, FakePsmEngine, pdf_path(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi(), test_ocr_page_cache_key_includes_pdf_fingerprint(), test_ocr_page_uses_cache()

### Community 84 - "pathlib"
Cohesion: 0.13
Nodes (4): join_text(), _git_commit(), run_pipeline(), _sha256()

### Community 110 - "VietOcrEngine"
Cohesion: 0.12
Nodes (4): _apply_pkg_resources_shim(), VietOcrEngine, postprocess(), postprocess_lines()

### Community 112 - "evaluate.py"
Cohesion: 0.08
Nodes (9): coverage(), end_to_end(), generation(), _parse_k_values(), retrieval(), main(), pipeline(), map_gold() (+1 more)

### Community 115 - "ocr_labels.py"
Cohesion: 0.16
Nodes (10): _display_label(), _fold(), _is_title(), merge_layout_labels(), needs_layout_pass(), recover_label(), _title_key(), test_layout_heading_requires_a_matching_title_and_preserves_body() (+2 more)

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 122 - "build.py"
Cohesion: 0.18
Nodes (8): build_document(), DocumentBuildResult, _git_commit(), _make_chunker(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract()

### Community 125 - "ParagraphChunker"
Cohesion: 0.23
Nodes (5): _aggregate_source_metadata(), finish_clause(), ParagraphChunker, _source_reference(), TestParagraphChunker

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 618 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `TestChunkIdMetadataInvariant`, `test_build.py`, `chunking/__init__.py`, `DocumentMeta`, `_parser_chunk`, `extractor.py`, `chunk.py`, `pathlib`, `.chunk`, `BaseChunker`, `build.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `DocumentMeta` (e.g. with `_aggregate_source_metadata()` and `ArticleChunker`) actually correct?**
  _`DocumentMeta` has 29 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.07382091592617908 - nodes in this community are weakly interconnected._
- **Why does `DocumentMeta` connect `DocumentMeta` to `FixedSizeChunker`, `classifier.py`, `ArticleChunker`, `LegalLabelTesseractEngine`, `parse_legal_structure`, `LegalAwareChunker`, `test_build.py`, `_parser_chunk`, `extractor.py`, `ClauseChunker`, `pathlib`, `.chunk`, `test_word.py`, `audit_pdf`, `build.py`, `LegalStructureParser`, `ParagraphChunker`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `LegalAwareChunker` (e.g. with `IdentityResolver` and `StructureRegistry`) actually correct?**
  _`LegalAwareChunker` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `patches.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1021021021021021 - nodes in this community are weakly interconnected._