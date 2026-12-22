# Literature Matrix — Vietnamese Labor Law Legal RAG

36+ verified peer-reviewed / arXiv / software references grouped across six research pillars, highlighting the specific research gap addressed by this paper.

| ID | Pillar | Citation | Venue / Year | Key Focus | Limitation / Gap Relative to This Work |
|---|---|---|---|---|---|
| L01 | RAG Foundations | Lewis et al. | NeurIPS 2020 | Retrieve-then-generate DPR+BART framework | General encyclopedia QA; no legal hierarchy, quote verification, or validity tracking |
| L02 | RAG Foundations | Guu et al. (REALM); Borgeaud et al. (RETRO) | ICML 2020 / 2022 | Retrieval-augmented pre-training | Requires pre-training compute; not auditable statutory QA |
| L03 | RAG Foundations | Gao et al. | arXiv 2023 | Taxonomy of Naive/Advanced/Modular RAG | Survey only; lacks Vietnamese statutory empirical failure audits |
| L04 | Retrieval | Robertson & Zaragoza (BM25) | FnTIR 2009 | Probabilistic lexical matching baseline | Needs Vietnamese word segmentation; sensitive to exact article-number hints |
| L05 | Retrieval | Karpukhin et al. (DPR); Reimers & Gurevych (SBERT/mSBERT) | EMNLP 2019–2020 | Dual-encoder dense retrieval | Truncation limits (256 tokens) hurt long statutory provisions |
| L06 | Retrieval | Wang et al. (MiniLM) | NeurIPS 2020 | Distilled compact multilingual backbone | Weak semantic precision on Vietnamese statutory paraphrases vs. larger models |
| L07 | Retrieval | Cormack et al. (RRF) | SIGIR 2009 | Parameter-free rank fusion (`k=60`) | Does not guarantee gains over strong single dense retriever on small curated dev sets |
| L08 | Retrieval | Chen et al. (BGE-M3); Xiao et al. (C-Pack) | ACL Findings / SIGIR 2024 | Multilingual, multi-granularity embeddings | Dense-only passage-mean pooling can surface giant appendix-merged chunks on OOD queries |
| L09 | Retrieval | Nogueira & Cho; Thakur et al. (BEIR) | arXiv 2019 / NeurIPS 2021 | Cross-encoder reranking & zero-shot IR benchmarking | General-domain benchmarks lack legal clause/point containment & validity checks |
| L10 | Legal NLP / RAG | Chalkidis et al. (LEGAL-BERT, LexGLUE) | EMNLP 2020 / ACL 2022 | English/EU legal pre-training & classification | Classification-centric; no Vietnamese labor law or grounded RAG funnel |
| L11 | Legal NLP / RAG | Guha et al. (LegalBench) | NeurIPS 2023 | 162 collaborative legal reasoning tasks (US) | Tests reasoning in isolation, not end-to-end retrieval + citation verification |
| L12 | Legal NLP / RAG | Pipitone & Alami (LegalBench-RAG) | arXiv 2024 | Precision-focused legal RAG retrieval benchmark | English contracts; no Vietnamese civil-law hierarchy or scanned-vs-DOCX audit |
| L13 | Legal NLP / RAG | Magesh et al. | JELS 2025 | Empirical audit of commercial legal AI tools (17–33% hallucination) | US common law commercial tools; motivates auditing beyond Hit@k in Vietnamese civil law |
| L14 | Legal NLP / RAG | Louis & Spanakis (BSARD); Louis et al. (LLeQA) | ACL 2022 / AAAI 2024 | French statutory retrieval & long-form RAG QA | French civil law; does not audit DOCX-vs-PDF/OCR gaps, article-number leakage, or `clause_intro` loss |
| L15 | Legal NLP / RAG | Goebel et al. (COLIEE 2023, 2024) | Springer 2024 | Japanese/Canadian statute & case retrieval/entailment | Shared-task focus; no end-to-end OOD abstention, overflow, or temporal validity audit |
| L16 | Vietnamese NLP/AI | Nguyen & Nguyen (PhoBERT) | EMNLP Findings 2020 | First monolingual Vietnamese RoBERTa | Monolingual encoder; requires word segmentation |
| L17 | Vietnamese NLP/AI | Nguyen et al. (ALQAC 2023); Do et al. (ALQAC 2024) | IEEE KSE 2023 / 2024 | Vietnamese statute retrieval & QA shared tasks | Focused on task accuracy/F2; does not audit DOCX-vs-OCR structural loss, multi-basis gold drift, or NLI verification funnels |
| L18 | Vietnamese NLP/AI | Dong et al. (VLegal-Bench) | arXiv 2025 | 10,450-sample Bloom-taxonomy VN legal LLM benchmark | Benchmarks LLM legal knowledge broadly; complements our system-level pipeline, chunking, leakage, and failure-mode audit |
| L19 | Grounding & Eval | Gao et al. (ALCE); Min et al. (FActScore); Es et al. (RAGAS) | EMNLP 2023 / EACL 2024 | Automatic citation, atomic factuality, and RAG evaluation | General QA/biography; legal claims require exact `document_id`, verbatim quote, clause/point scope, and validity status |
| L20 | Grounding & Eval | Maynez et al.; Ji et al.; Liu et al. (Lost in the Middle) | ACL 2020 / ACM CSUR 2023 / TACL 2024 | Faithfulness, hallucination taxonomy, long-context position bias | Motivates separating automated NLI support from true legal completeness and flagging oversized chunks |
| L21 | NLI / Models / OCR | He et al. (DeBERTa, DeBERTaV3); Laurer et al. (NLI) | ICLR 2021 / 2023; Pol. Anal. 2024 | Backbone for `mDeBERTa-v3-base-mnli-xnli` verifier | Threshold (0.80) uncalibrated on Vietnamese legal text without human labels |
| L22 | NLI / Models / OCR | Dettmers et al. (QLoRA); Qwen Team (Qwen2.5) | NeurIPS 2023 / arXiv 2024 | 4-bit NF4 quantization and Qwen2.5-7B-Instruct generator | Enables reproducible single-T4 inference, with JSON-format failure trade-offs |
| L23 | NLI / Models / OCR | Smith (Tesseract); Du et al. (PP-OCR); VietOCR | ICDAR 2007 / arXiv 2020 / SW | OCR engines benchmarked on scanned Vietnamese decrees | Highlights high CER on scanned legal layouts vs. native DOCX extraction |
| L24 | Statistics | McNemar (1947); Wilson (1927) | Psychometrika 1947 / JASA 1927 | Exact paired test & binomial CI | Prevents overclaiming noisy deltas (e.g., BGE-M3 vs. RRF on n=95) |

## Identified Research Gap

Prior legal RAG studies largely optimize retrieval metrics (Recall@k, MRR, F2) on clean corpora or evaluate commercial English legal tools. In **Vietnamese civil-law RAG**, four compounding failure layers remain under-audited together: (1) **source-format structural corruption** (scanned PDF/OCR vs. native Word hierarchy), (2) **benchmark inflation** (explicit article-number hints and single-basis gold labels across multi-instrument regulations), (3) **the retrieval-to-grounding drop-off** (gap between Hit@5 and verified, gold-linked, exact-quote NLI-supported claims, including missing `clause_intro` parent context), and (4) **operational safety risks** (OOD queries triggering oversized chunk overflow and unverified `unknown` legal validity metadata). Our study provides a checksum-locked, failure-aware empirical audit addressing all four layers alongside controlled chunking, metadata, leakage, reranking, and generation ablations.
