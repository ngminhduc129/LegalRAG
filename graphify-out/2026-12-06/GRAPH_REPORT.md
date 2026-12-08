# Graph Report - LegalRAG  (2026-12-06)

## Corpus Check
- 655 files · ~522,792 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 134 file(s) not represented in the graph (top: .jsonl 115, .pptx 5, .pkl 4)

## Summary
- 1577 nodes · 3381 edges · 127 communities (62 shown, 65 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 203 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `01d335fb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- retrieval.py
- DenseIndex
- LineClassifier
- classifier.py
- config.py
- parse_legal_structure
- validator.py
- LegalAwareChunker
- _parser_chunk
- BM25Index
- extractor.py
- prompt.py
- re
- base.yml
- study_clause_intro.py
- _parser_chunk
- evaluate.py
- retrieve.py
- ocr_page
- .chunk
- Metrics
- BaseChunker
- audit.py
- compute_cer.py
- pathlib
- DocumentMeta
- legal_rag/pipeline.py
- LegalStructureParser
- PaddleEngine
- json
- documents
- legal_aware.py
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
- build.py
- evaluation.py
- build_gold_retrieval.py
- legal_aware
- experiment
- legal_aware
- experiment
- inference.py
- ocr.py
- measure_chunk_tokens.py
- LineInfo
- ParserState
- cnn
- legal-rag
- VLLM
- DenseIndex
- run_pipeline
- ClauseChunker
- test_ocr.py
- .parse_output
- audit_dev_pipeline.py
- ArticleChunker
- kilo.json
- vllm_serving.sh
- LLM_benchmark
- VietOcrEngine
- EasyOcrEngine
- RankedDev
- main
- render_page
- TestLaborCode2019Benchmarks
- chunk.py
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
9. `FixedSizeChunker` - 22 edges
10. `DenseIndex` - 22 edges

## Surprising Connections (you probably didn't know these)
- `_audit()` --uses--> `PdfAudit`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/corpus/audit.py
- `test_build_fails_on_chunk_id_invariant_violation()` --uses--> `ParseResult`  [INFERRED]
  tests/unit/test_build.py → src/legal_rag/parsing/parser.py
- `run_vietocr_on_images()` --calls--> `VietOcrEngine`  [INFERRED]
  tests/cer/compute_cer.py → src/legal_rag/corpus/ocr.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `ArticleChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py
- `TestBaselineChunkerCorpusMetadata` --uses--> `ClauseChunker`  [INFERRED]
  tests/unit/test_chunking.py → src/legal_rag/chunking/legal_aware.py

## Import Cycles
- None detected.

## Communities (127 total, 65 thin omitted)

### Community 0 - "retrieval.py"
Cohesion: 0.05
Nodes (55): check_coverage(), chunk_clause_key(), chunk_key(), coverage_report(), CoverageResult, load_chunks(), _ref_in_index(), _aggregate() (+47 more)

### Community 1 - "DenseIndex"
Cohesion: 0.15
Nodes (4): rrf_fusion(), run_hybrid_retrieval(), weighted_fusion(), TestHybridFusion

### Community 2 - "LineClassifier"
Cohesion: 0.12
Nodes (4): is_legal_reference_continuation(), LineClassifier, looks_like_clause_number_only(), TestClassifier

### Community 3 - "classifier.py"
Cohesion: 0.10
Nodes (9): extract_article_number(), has_signature_title_anywhere(), is_appendix_heading(), is_appendix_start(), is_signature_end(), is_signature_start(), is_signature_title(), match_article_heading() (+1 more)

### Community 4 - "config.py"
Cohesion: 0.11
Nodes (19): BaselineChunkingConfig, BM25Config, ChunkingConfig, CorpusConfig, _deep_merge(), DenseConfig, EvaluationConfig, ExperimentConfig (+11 more)

### Community 5 - "parse_legal_structure"
Cohesion: 0.11
Nodes (7): clean_line(), is_ref_like_title(), parse_legal_structure(), _parse(), TestEdgeCases, TestParser, TestSignatureAndAppendix

### Community 6 - "validator.py"
Cohesion: 0.14
Nodes (11): _chunk_articles(), ends_mid_sentence(), find_legal_references(), is_short_title(), is_suspicious_ending(), is_truncated_title(), PostParseValidator, validate_chunks() (+3 more)

### Community 9 - "BM25Index"
Cohesion: 0.11
Nodes (6): bm25(), BM25Index, build_bm25_index(), tokenize_vietnamese(), test_indexes_and_evaluator_select_the_same_corpus(), TestBM25

### Community 10 - "extractor.py"
Cohesion: 0.16
Nodes (8): extract_pdf_lines(), main(), _page_lines(), parse_corpus(), save_corpus(), __getattr__(), is_page_number(), ParseResult

### Community 11 - "prompt.py"
Cohesion: 0.12
Nodes (13): main(), GenerationResult, QwenGenerator, build_messages(), check_citation_grounding(), extract_citations(), format_context(), _is_expired() (+5 more)

### Community 12 - "re"
Cohesion: 0.05
Nodes (26): clean_content(), clean_metadata_field(), is_page_number(), is_superscript_footnote(), is_suspicious_ending(), remove_known_footnote_number(), remove_superscript_footnote(), _display_label() (+18 more)

### Community 13 - "base.yml"
Cohesion: 0.05
Nodes (41): aug, image_aug, masked_language_model, dataloader, num_workers, pin_memory, dataset, data_root (+33 more)

### Community 14 - "study_clause_intro.py"
Cohesion: 0.26
Nodes (12): prepare(), apply_repair(), collect_new_chunks(), compact(), missing_context(), nfc(), passage(), prepare() (+4 more)

### Community 17 - "evaluate.py"
Cohesion: 0.09
Nodes (10): audit(), build(), build_docx(), coverage(), end_to_end(), generation(), _parse_k_values(), retrieval() (+2 more)

### Community 18 - "retrieve.py"
Cohesion: 0.19
Nodes (7): dense(), _display_results(), hybrid(), rerank(), _validity_label(), HybridRetriever, test_result_validity_uses_metadata_and_as_of_date()

### Community 19 - "ocr_page"
Cohesion: 0.18
Nodes (12): _cache_dir(), _cache_matches(), _cache_path(), _config_hash(), _config_params(), load_cached_pages(), ocr_page(), OcrEngine (+4 more)

### Community 20 - ".chunk"
Cohesion: 0.15
Nodes (3): IdentityResolver, StructureRecord, StructureRegistry

### Community 23 - "audit.py"
Cohesion: 0.10
Nodes (18): audit_pdf(), audit_registry(), count_binary_corruption(), main(), PageAudit, PdfAudit, write_audit_report(), check_page_quality() (+10 more)

### Community 24 - "compute_cer.py"
Cohesion: 0.11
Nodes (9): apply_pkg_resources_shim(), cer(), levenshtein(), main(), normalize(), read_gt(), read_tesseract(), run_vietocr_on_images() (+1 more)

### Community 25 - "pathlib"
Cohesion: 0.11
Nodes (5): load_chunks(), main(), sha256_file(), save_index(), validate_index()

### Community 26 - "DocumentMeta"
Cohesion: 0.09
Nodes (13): _cached_registry(), DocumentMeta, DocumentRegistry, load_registry(), RegistryError, resolve_document(), test_invalid_date_rejected(), test_invalid_status_rejected() (+5 more)

### Community 27 - "legal_rag/pipeline.py"
Cohesion: 0.15
Nodes (9): _git_commit(), validate_chunk_id_invariant(), build_word(), chunk_paragraphs(), _extract(), _git_commit(), run_pipeline(), _sha256() (+1 more)

### Community 28 - "LegalStructureParser"
Cohesion: 0.27
Nodes (4): is_noise_line(), join_text(), LegalStructureParser, make_chunk()

### Community 30 - "json"
Cohesion: 0.22
Nodes (4): bundle_rows(), compare(), read_generation(), write_json()

### Community 31 - "documents"
Cohesion: 0.13
Nodes (14): documents, doc_type, document_id, document_name, document_number, effective_from, effective_to, expected_articles (+6 more)

### Community 32 - "legal_aware.py"
Cohesion: 0.15
Nodes (7): _aggregate_source_metadata(), finish_clause(), join_text(), make_chunk(), _safe_id_part(), _source_reference(), TestSafeIdPart

### Community 34 - "BaseRetriever"
Cohesion: 0.10
Nodes (3): BaseRetriever, Reranker, run_reranker()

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

### Community 58 - "build.py"
Cohesion: 0.16
Nodes (10): build_document(), DocumentBuildResult, _make_chunker(), _resolve_ocr_pages(), run_corpus_build(), _sha256(), check_pdf_page_quality(), get_engine() (+2 more)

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

### Community 68 - "ocr.py"
Cohesion: 0.18
Nodes (4): _atomic_write_json(), _normalize_lang(), postprocess(), postprocess_lines()

### Community 69 - "measure_chunk_tokens.py"
Cohesion: 0.33
Nodes (4): build_text(), load_config_model(), main(), percentile()

### Community 72 - "cnn"
Cohesion: 0.22
Nodes (8): backbone, cnn, hidden, ks, pretrained, ss, pretrain, weights

### Community 78 - "DenseIndex"
Cohesion: 0.13
Nodes (5): bm25(), dense(), hybrid(), build_dense_index(), DenseIndex

### Community 79 - "run_pipeline"
Cohesion: 0.06
Nodes (19): lines(), pdf(), _apply_one(), apply_page_patches(), _check_ocr_evidence(), lcs_coverage(), _lcs_len(), load_patches() (+11 more)

### Community 81 - "test_ocr.py"
Cohesion: 0.13
Nodes (9): ocr_document(), _one(), FakeEngine, FakePsmEngine, pdf_path(), test_get_engine_unknown(), test_ocr_document_selected_pages(), test_ocr_page_cache_key_includes_dpi() (+1 more)

### Community 83 - "audit_dev_pipeline.py"
Cohesion: 0.29
Nodes (8): main(), arm(), paired_binary(), quote_rate(), recover_json_prefix(), saved_functions(), test_contract(), read_jsonl()

### Community 116 - "render_page"
Cohesion: 0.33
Nodes (3): OcrError, render_page(), test_render_page()

### Community 125 - "chunk.py"
Cohesion: 0.14
Nodes (13): clean_chunk(), load_chunks(), save_chunks(), save_csv(), save_jsonl(), all_baselines(), article(), clause() (+5 more)

## Knowledge Gaps
- **2 isolated node(s):** `LLM_benchmark`, `legal-rag`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 645 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DocumentMeta` connect `DocumentMeta` to `legal_aware.py`, `Any`, `LineClassifier`, `test_build.py`, `FixedSizeChunker`, `parse_legal_structure`, `LegalAwareChunker`, `_parser_chunk`, `extractor.py`, `study_clause_intro.py`, `run_pipeline`, `ClauseChunker`, `ArticleChunker`, `audit.py`, `build.py`, `legal_rag/pipeline.py`, `LegalStructureParser`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `DocumentMeta` (e.g. with `collect_new_chunks()` and `_aggregate_source_metadata()`) actually correct?**
  _`DocumentMeta` has 29 INFERRED edges - model-reasoned connections that need verification._
- **What connects `LLM_benchmark`, `legal-rag` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `retrieval.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05319355464958261 - nodes in this community are weakly interconnected._
- **Why does `LegalAwareChunker` connect `LegalAwareChunker` to `legal_aware.py`, `Any`, `TestChunkIdMetadataInvariant`, `test_build.py`, `build.py`, `_parser_chunk`, `study_clause_intro.py`, `_parser_chunk`, `.chunk`, `BaseChunker`, `DocumentMeta`, `legal_rag/pipeline.py`, `chunk.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `LegalAwareChunker` (e.g. with `collect_new_chunks()` and `IdentityResolver`) actually correct?**
  _`LegalAwareChunker` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `LineClassifier` be split into smaller, more focused modules?**
  _Cohesion score 0.1225296442687747 - nodes in this community are weakly interconnected._