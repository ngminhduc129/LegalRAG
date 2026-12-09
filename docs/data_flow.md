# Luồng dữ liệu theo tệp

Tài liệu này ghi rõ tệp nào đọc tệp nào và ghi ra tệp nào, cho run đang phục vụ `docx_nemotron_20261209_f98de17c` và baseline đánh giá Qwen `docx_full_9f23cb`. Sơ đồ khối ở [system_flow.md](system_flow.md); tài liệu này đi theo đường dẫn tệp cụ thể.

## Sơ đồ tệp

```mermaid
flowchart TD
    REG["configs/corpus/documents.yaml"] --> WR["src/legal_rag/corpus/word_registry.py"]
    DOCX["data/raw/docx/*.docx<br/>22 văn bản"] --> WR
    WR --> WORD["src/legal_rag/corpus/word.py"]
    WORD --> PARSER["src/legal_rag/parsing/parser.py"]
    PARSER --> CHUNKER["src/legal_rag/chunking/legal_aware.py"]
    CHUNKER --> CORPUS["data/chunks/docx_legal_v1/all_legal_aware.jsonl"]
    CHUNKER --> BYDOC["data/chunks/docx_legal_v1/by_document/*.jsonl"]
    CHUNKER --> MANIFEST["run_manifest.json<br/>metrics.json"]

    CORPUS --> NB["notebooks/colab_embedding_all.ipynb"]
    NB --> BGE["output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl"]
    NB --> MINI["output/embeddings/.../minilm.pkl"]
    NB --> EMBCFG["output/embeddings/.../config.json<br/>metrics.json"]

    DEVQA["data/qa/dev_no_article_numbers_20261203.jsonl<br/>95 câu dev"] --> PREP["output/diagnostics/docx_full_9f23cb/prepare.py"]
    TESTQA["data/qa/gold_retrieval.jsonl<br/>300 câu test"] --> PREP
    CORPUS --> PREP
    BGE --> PREP
    MINI --> PREP
    PREP --> LOCK["lock.json<br/>inputs.zip"]
    LOCK --> RETR["retrieve.py (Colab T4)"]
    RETR --> RETJSON["retrieval.json<br/>dev_inputs.json<br/>test_inputs.json"]
    RETJSON --> QGEN["generate.py (Qwen2.5-7B NF4)"]
    QGEN --> PRED["docx_full_9f23cb/dev/*<br/>baseline Qwen"]
    LOCK --> QPROFILE["docx_full_9f23cb/profile.json<br/>baseline Qwen"]

    RETJSON --> NGEN["run_generator_dev.py<br/>Nemotron qua OpenRouter"]
    NGEN --> NPRED["docx_nemotron_.../dev/*<br/>checkpoint + metrics"]
    NLOCK["docx_nemotron_.../lock.json"] --> NPROFILE["src/legal_rag/serving/profile.json"]

    CORPUS --> MOUNT1["/artifacts/corpus.jsonl"]
    BGE --> MOUNT2["/artifacts/bge.pkl"]
    NPROFILE --> RUNTIME["src/legal_rag/serving/runtime.py"]
    MOUNT1 --> RUNTIME
    MOUNT2 --> RUNTIME
    RUNTIME --> API["src/legal_rag/serving/api.py"]
    API --> GROUND["src/legal_rag/serving/grounding.py"]
    API --> GENEP["OpenRouter endpoint<br/>GENERATOR_BASE_URL"]
    API --> UI["src/legal_rag/serving/static/app.js"]
```

## A. Dựng corpus DOCX

| Bước | Đọc | Ghi |
|---|---|---|
| 1. Nạp danh mục | `configs/corpus/documents.yaml` | danh sách `DocumentMeta` trong bộ nhớ |
| 2. Trích Word | `data/raw/docx/*.docx` | paragraph + số trang tạm trong thư mục build |
| 3. Phân tích pháp lý | paragraph đã trích | cấu trúc Chương/Mục/Điều/Khoản/Điểm |
| 4. Chunk | cấu trúc đã parse | chunk theo `legal_aware` |
| 5. Ghi kết quả | chunk trong bộ nhớ | `data/chunks/docx_legal_v1/all_legal_aware.jsonl` |

Mã chính:

- `src/legal_rag/cli/pipeline.py` — không truyền PDF thì gọi `build_word_registry`.
- `src/legal_rag/corpus/word_registry.py` — đọc registry, ghép các phần của cùng một văn bản, ghi `all_legal_aware.jsonl` và `by_document/<document_id>.jsonl`.
- `src/legal_rag/corpus/word.py` — gọi Word để lấy paragraph, chuẩn hoá NFC, gọi parser và chunker.
- `src/legal_rag/parsing/parser.py` — nhận diện cấu trúc pháp lý.
- `src/legal_rag/chunking/legal_aware.py` — tạo chunk, giữ `document_id`, Điều/Khoản/Điểm, trang.

Đầu ra của run `docx_legal_v1`:

```text
data/chunks/docx_legal_v1/
├── all_legal_aware.jsonl       # 5.527 chunk, 5.439 chunk retrieval_eligible
├── by_document/
│   ├── labor_code_2019.jsonl
│   ├── nd_10_2024.jsonl
│   └── ...                     # 22 văn bản
├── run_manifest.json           # SHA-256 nguồn, số trang, cảnh báo parser
└── metrics.json                # documents / chunks / retrieval_eligible
```

Lệnh dựng lại (theo README, cần Windows + Microsoft Word):

```powershell
legal-rag pipeline --run-id <run_id_moi>
```

`all_legal_aware.jsonl` hiện có SHA-256:

```text
48c38adc9184fc453820553b69e12fb010c23733632f31e14356c46f275af4e6
```

Đây chính là `corpus_sha256` trong `src/legal_rag/serving/profile.json`.

## B. Tạo embedding

| Bước | Đọc | Ghi |
|---|---|---|
| Encode BGE-M3 | `data/chunks/docx_legal_v1/all_legal_aware.jsonl` | `output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl` |
| Encode MiniLM (đối chứng) | cùng file chunk | `output/embeddings/docx_t4_20261206_173353_43588f5c/minilm.pkl` |
| Ghi cấu hình | tham số chạy | `config.json`, `metrics.json` |
| Đánh giá dev | chunk + dev questions | `bge_m3_dev_top10.json`, `minilm_dev_top10.json`, `dev_retrieval_metrics.json` |

Mã chính: `notebooks/colab_embedding_all.ipynb` (Colab T4).

Run `docx_t4_20261206_173353_43588f5c`:

- BGE-M3: 5.439 vector × 1.024 chiều, `bge_m3.pkl` SHA-256 `2519d7598ef3d3de7c9e53883af1bf554666c160845dca1e9407cf23c740d93f`.
- MiniLM: 5.439 vector × 384 chiều, `minilm.pkl` SHA-256 `e07fc8e67c1abdc8099ec4a9d9e2d364867e487d49d45d339257d9169c97e82e`.
- `bge_m3.pkl` là `index_sha256` trong `profile.json`.

Có thể dựng index dense một model bằng CLI thay vì notebook:

```powershell
legal-rag index dense data/chunks/docx_legal_v1/all_legal_aware.jsonl `
  --model BAAI/bge-m3 --max-length 512 `
  --output output/embeddings/<run_id>/bge_m3.pkl
```

## C. Khoá run nghiên cứu

Thư mục `output/diagnostics/docx_full_9f23cb/` là một run tự chứa script và đầu vào:

| Tệp | Vai trò |
|---|---|
| `prepare.py` | Đóng gói đầu vào, tính SHA-256, ghi `inputs.zip` và `lock.json` |
| `lock.json` | Khoá corpus, dev/test, index, runner, prompt, tham số generation |
| `retrieve.py` | Chạy trên Colab T4, sinh ranking và `*_inputs.json` |
| `generate.py` | Chạy Qwen2.5-7B-Instruct NF4, sinh dự đoán và audit |
| `retrieval.json` | Ranking top-50 của `mini`, `bge`, `bm25`; top-10 của `rrf` |
| `dev/dev_predictions.jsonl` | Câu trả lời thô + chunk đã dùng cho 95 câu dev |
| `dev/dev_citation_audit.jsonl` | Kết quả kiểm nguồn/quote/NLI từng claim |
| `dev/metrics_dev.json` | Metric dev của run |

Chuỗi đọc/ghi:

```text
data/qa/dev_no_article_numbers_20261203.jsonl ─┐
data/qa/gold_retrieval.jsonl ──────────────────┤
data/chunks/docx_legal_v1/all_legal_aware.jsonl ┤ prepare.py ─> lock.json + inputs.zip
output/embeddings/.../bge_m3.pkl ──────────────┤
output/embeddings/.../minilm.pkl ──────────────┘
                                                      │
                                                      v
                                              retrieve.py ─> retrieval.json + *_inputs.json
                                                      │
                                                      v
                                              generate.py ─> dev/dev_predictions.jsonl
                                                             dev/dev_citation_audit.jsonl
                                                             dev/metrics_dev.json
```

`lock.json` khoá các SHA-256 đã kiểm tra:

| Tệp nguồn | SHA-256 trong lock |
|---|---|
| `all_legal_aware.jsonl` | `48c38adc9184fc453820553b69e12fb010c23733632f31e14356c46f275af4e6` |
| `bge_m3.pkl` | `2519d7598ef3d3de7c9e53883af1bf554666c160845dca1e9407cf23c740d93f` |
| `dev_no_article_numbers_20261203.jsonl` | `3422309f5c9a006c792b3558ee9cabb912e44a907fc93cae5f3062ec62b6c0da` |
| `gold_retrieval.jsonl` | `858f2ccd8b5441a6a1cee3d2f6b4359492c97a65083994fb211e6b888b51ec90` |

## C2. Run Nemotron exploratory

Run `docx_nemotron_20261209_f98de17c` dùng lại đúng 95 câu dev và `retrieval.json` của run Qwen, không retrieve lại:

| Tệp | Vai trò |
|---|---|
| `lock.json` | Khoá corpus, index, prompt, top-5, seed; ghi `run_mode=exploratory`, `reproducible=false`, generator Nemotron, revision/quantization/decoding `TBD` |
| `profile.json` | Bản chiếu của lock, dùng cho script đánh giá |
| `retrieval.json` | Copy từ run Qwen sau khi kiểm tra top-5 khớp từng câu |
| `dev/dev_predictions.jsonl` | Output thô + result cho từng câu đã chạy |
| `dev/dev_citation_audit.jsonl` | Audit nguồn/quote/NLI từng claim |
| `dev/metrics_dev.json` | Chỉ sinh khi đủ 95/95 |
| `dev/progress.json` | Sinh khi còn thiếu câu, ghi số đã checkpoint |

`scripts/run_generator_dev.py` gọi generator qua `GENERATOR_BASE_URL`, dùng `messages()`/`screen()` và NLI của profile. Mỗi câu được ghi ngay, nên quota free 50 request/ngày chỉ làm chậm run, không mất kết quả đã chạy.

## D. Từ lock sang profile

`src/legal_rag/serving/profile.py` chiếu `lock.json` thành profile. Serving chỉ đọc một profile cố định; script đánh giá nhận `--profile`.

```text
docx_nemotron_20261209_f98de17c/lock.json
        │  from_lock()
        ├──> docx_nemotron_20261209_f98de17c/profile.json   (đánh giá)
        └──> src/legal_rag/serving/profile.json              (phục vụ)
                  │  read_profile() + kiểm tra prompt_sha256
                  v
             src/legal_rag/serving/runtime.py

docx_full_9f23cb/lock.json
        │  from_lock()
        └──> docx_full_9f23cb/profile.json                   (baseline Qwen, chỉ đánh giá)
```

Test `tests/unit/test_serving.py::test_locked_profile` kiểm tra profile phục vụ khớp lock Nemotron; `test_evaluation_profile_matches_lock` kiểm tra profile Qwen khớp lock Qwen. Cả hai test bỏ qua nếu artifact `output/` không có trên máy.

## E. Khởi động API

| Tệp | Đọc | Ghi / tác dụng |
|---|---|---|
| `compose.yaml` | `.env` | bind corpus → `/artifacts/corpus.jsonl`, index → `/artifacts/bge.pkl` |
| `src/legal_rag/serving/runtime.py` | `profile.json`, corpus, index | kiểm SHA-256, nạp BGE-M3 + mDeBERTa vào bộ nhớ |
| `src/legal_rag/serving/api.py` | runtime đã nạp | mở `/health/*`, `/v1/retrieve`, `/v1/answer`, `/ui` |
| `Dockerfile` | `src/legal_rag/serving/` | copy mã và static vào image |

Thứ tự kiểm tra khi khởi động:

```text
profile.json
  ├─ corpus_sha256  ── so với /artifacts/corpus.jsonl
  ├─ index_sha256   ── so với /artifacts/bge.pkl
  └─ prompt_sha256  ── so với chuỗi prompt trong profile
```

Nếu một checksum lệch, runtime không nạp và `/health/ready` trả `503`.

## F. Một câu hỏi đi qua những tệp nào

```text
Trình duyệt
  │  POST /v1/answer {"question": "..."}
  v
src/legal_rag/serving/static/app.js
  │  fetch /health/ready (khi tải trang)
  │  fetch /v1/answer
  v
src/legal_rag/serving/api.py :: answer()
  │
  ├─ runtime.search(question)
  │    ├─ src/legal_rag/serving/runtime.py
  │    ├─ BGE-M3 encode câu hỏi
  │    ├─ cosine với /artifacts/bge.pkl
  │    └─ top-5 chunk từ /artifacts/corpus.jsonl
  │
  ├─ src/legal_rag/serving/grounding.py :: messages()
  │    ├─ prompt từ profile.json
  │    ├─ context S1–S5 + Điều/Khoản/Điểm + hiệu lực
  │    └─ gửi GENERATOR_BASE_URL /chat/completions
  │
  ├─ src/legal_rag/serving/grounding.py :: screen()
  │    ├─ parse JSON claim
  │    ├─ kiểm source nằm trong S1–S5
  │    ├─ kiểm document_id khớp chunk
  │    ├─ kiểm quote nguyên văn trong content
  │    ├─ NLI mDeBERTa, ngưỡng 0.8
  │    └─ chỉ giữ claim automated_support
  │
  └─ response: status, answer, claims, sources, retrieved_chunk_ids
       │
       v
src/legal_rag/serving/static/app.js
  ├─ badge status
  ├─ nội dung answer
  ├─ thẻ trích dẫn + hiệu lực
  └─ panel sources (5 chunk, điểm, nội dung)
```

Lưu ý: `src/legal_rag/generation/prompt.py` là prompt của pipeline nghiên cứu (`scripts/run_colab_generation.py`), không phải prompt phục vụ. API dùng `src/legal_rag/serving/grounding.py` với prompt lấy từ `profile.json`.

## G. Tệp nào là nguồn sự thật

| Câu hỏi | Tệp trả lời |
|---|---|
| Văn bản nào được đưa vào? | `configs/corpus/documents.yaml` |
| Chunk nào được retrieve? | `data/chunks/docx_legal_v1/all_legal_aware.jsonl` |
| Vector của chunk? | `output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl` |
| Run nghiên cứu Qwen khoá gì? | `output/diagnostics/docx_full_9f23cb/lock.json` |
| Run đang phục vụ khoá gì? | `output/diagnostics/docx_nemotron_20261209_f98de17c/lock.json` |
| API đang phục vụ gì? | `src/legal_rag/serving/profile.json` |
| Baseline Qwen ở đâu? | `output/diagnostics/docx_full_9f23cb/profile.json` + `dev/` |
| Dev Nemotron đã chạy đến đâu? | `output/diagnostics/docx_nemotron_20261209_f98de17c/dev/progress.json` |

## H. Kiểm chứng

```powershell
# 1. Corpus và index khớp checksum trong profile
$env:CORPUS_PATH = (Resolve-Path data/chunks/docx_legal_v1/all_legal_aware.jsonl).Path
$env:INDEX_PATH = (Resolve-Path output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl).Path
python -m legal_rag.serving.runtime

# 2. API trả đúng 5 chunk như ranking đã khoá
python scripts\verify_serving.py retrieve --run output\diagnostics\docx_full_9f23cb

# 3. Grounding tái lập đúng output Qwen gốc
python scripts\verify_serving.py replay --run output\diagnostics\docx_full_9f23cb `
  --profile output\diagnostics\docx_full_9f23cb\profile.json

# 4. Chạy tiếp dev Nemotron (checkpoint, không retrieve lại)
python scripts\run_generator_dev.py `
  --run output\diagnostics\docx_full_9f23cb `
  --output output\diagnostics\docx_nemotron_20261209_f98de17c `
  --profile output\diagnostics\docx_nemotron_20261209_f98de17c\profile.json `
  --resume --pause 3
```

Mỗi lệnh ghi một thư mục mới trong `output/diagnostics/` gồm `config.json`, `run.log`, `metrics.json`; không ghi đè kết quả cũ. Lần đầu cần cache mô hình cục bộ (chạy `docker compose run --rm prepare` hoặc `python -m legal_rag.serving.runtime` khi có mạng).
