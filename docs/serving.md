# Phục vụ run Nemotron exploratory

Chạy các lệnh PowerShell từ gốc repo với Docker Desktop ở chế độ Linux containers. Image chứa mã phục vụ, cấu hình suy luận và thư viện CPU. Container tự chạy BGE-M3 và mDeBERTa; generator được gọi qua một endpoint tương thích OpenAI. Qwen không nằm trong đường phục vụ và chỉ còn dùng cho đánh giá local/Colab.

Sơ đồ luồng end-to-end: [system_flow.md](system_flow.md). Luồng theo tệp: [data_flow.md](data_flow.md).

## Kiến trúc

```text
Trình duyệt
   │
   ▼
FastAPI trong container
   ├─ BGE-M3 encoder + bge.pkl       (local, CPU)
   ├─ mDeBERTa NLI                   (local, CPU)
   └─ OpenRouter /chat/completions   (Nemotron)
```

`src/legal_rag/serving/profile.json` là bản chiếu của `output/diagnostics/docx_nemotron_20261209_f98de17c/lock.json`. Run này được ghi rõ:

```json
{
  "run_mode": "exploratory",
  "reproducible": false,
  "generator": "nvidia/nemotron-3-ultra-550b-a55b:free",
  "generator_revision": "TBD",
  "quantization": "TBD",
  "chat_template": "TBD",
  "decoding": "TBD"
}
```

Vì endpoint free không công bố revision, quantization và decoding, run **không tái lập được** và không tương đương run nghiên cứu Qwen `docx_full_9f23cb`.

## Khởi động

Từ bản clone mới trong Codespace hoặc Docker Desktop, chạy:

```sh
docker compose up
```

Compose tự lấy `bge_m3.pkl` từ ZIP trong `data/archives/embeddings/`, xác minh SHA-256 và lưu vào volume `serving-index`. Lần đầu cần mạng để tải mô hình. API khởi động sau khi job chuẩn bị thành công. Mở cổng 8000 trong Codespace và xem `/health/ready`.

Tra cứu chạy với cấu hình mặc định. Để sinh câu trả lời, sao chép `.env.example` thành `.env` và cấu hình generator. Nếu dùng `.env` cũ trỏ tới tệp pickle chưa có, để trống `INDEX_PATH` để dùng ZIP trong repo.

Trong `.env`:

| Biến | Ý nghĩa |
|---|---|
| `GENERATOR_BASE_URL` | Base URL tương thích OpenAI, gồm `/v1`; mặc định `https://openrouter.ai/api/v1` |
| `GENERATOR_API_KEY` | Khóa OpenRouter; không commit |
| `GENERATOR_MODEL_ID` | Để trống thì dùng `generator` trong profile |
| `GENERATOR_DISABLE_REASONING` | `1` để gửi `reasoning: {"enabled": false}` cho model free |

Quyền truy cập endpoint bao gồm việc gửi câu hỏi và năm đoạn luật được truy hồi. Sau khi sửa môi trường, chạy lại `docker compose up -d api`.

Job `prepare` kiểm tra checksum corpus và index, đối chiếu danh sách chunk, tải các tệp mô hình đúng revision và kiểm tra nội dung với Git blob ID hoặc SHA-256 từ Hugging Face. API đọc cùng volume ở chế độ chỉ đọc, kiểm tra lại khi khởi động và nạp mô hình một lần. `/health/live` kiểm tra tiến trình. `/health/ready` trả trạng thái pipeline cục bộ, `run_id`, `run_mode`, `reproducible` và `generator`. Khi một thành phần cục bộ lỗi, xem `docker compose logs api`.

## Gọi API

```powershell
$body = @{question='Người lao động cần báo trước bao lâu khi nghỉ việc?'} | ConvertTo-Json
$params = @{Method='Post'; ContentType='application/json; charset=utf-8'; Body=[Text.Encoding]::UTF8.GetBytes($body)}
Invoke-RestMethod http://127.0.0.1:8000/v1/retrieve @params
Invoke-RestMethod http://127.0.0.1:8000/v1/answer @params
```

`hits` trả thứ tự và điểm của năm đoạn. `word_start` và `word_end` xác định tệp, phần, đoạn và trang vật lý của Word. `claims` trong câu trả lời chỉ gồm nhận định vượt kiểm tra nguồn, câu trích và NLI. Mỗi nhận định có `location.validity` để hiển thị hiệu lực ngay cạnh câu trả lời. `/v1/answer` cũng trả `sources` gồm chính năm đoạn đã truy xuất, điểm và nội dung, để giao diện hiển thị nguồn mà không gọi lại retrieval. `status` phân biệt `answered`, `insufficient_evidence` và `invalid_json`. Khi dịch vụ generator lỗi, HTTP trả 502, 503 hoặc 504. Hệ thống hỗ trợ tra cứu và cần người có chuyên môn thẩm định trước khi áp dụng vào vụ việc.

## Giao diện chat

Mở `http://127.0.0.1:8000/ui/` sau khi API sẵn sàng. Giao diện là HTML/CSS/JS tĩnh nằm trong `src/legal_rag/serving/static/`, được FastAPI phục vụ tại `/ui`; `GET /` chuyển hướng sang `/ui/`. Không cần bước build hay dịch vụ frontend riêng, và không dùng CDN nên chạy được trong mạng offline của container.

Giao diện gọi `/health/ready` khi tải trang để hiện trạng thái pipeline. Banner cảnh báo khi `run_mode` là `exploratory` hoặc `reproducible` là `false`, và cảnh báo riêng khi `generator.substitute` là `true` (model override khác profile). Mỗi câu hỏi gửi độc lập tới `/v1/answer`; lịch sử chỉ nằm ở trình duyệt. Câu trả lời hiển thị badge `status`, nội dung đã lọc, thẻ trích dẫn kèm Điều/Khoản/Điểm, trang và badge hiệu lực, cùng panel `sources` gập mở. Nút “Cuộc trò chuyện mới” xoá nội dung trên trang, không gửi dữ liệu đi đâu.

Các trạng thái hiệu lực chưa xác minh hiển thị màu xám “Chưa xác minh”, không tự nhận là còn hiệu lực. Banner exploratory ghi rõ kết quả có thể thay đổi và không tái lập.

## Đổi model qua `GENERATOR_MODEL_ID`

Đây là cơ chế thay thế rollback sang Qwen:

```powershell
$env:GENERATOR_MODEL_ID="<provider>/<model>"
```

- Để trống: dùng `generator` trong profile.
- Khác profile: `/health/ready` ghi `substitute: true`; UI hiện cảnh báo **model override**.
- Không có metric nào được gán cho model override. Muốn đổi model mặc định lâu dài, tạo lock/profile mới và chạy lại dev, không sửa metric cũ.

## Chạy dev 95 câu

`scripts/run_generator_dev.py` dùng đúng câu hỏi dev, đúng top-5 đã khoá trong `retrieval.json`, prompt và grounding/NLI của profile. Script không retrieve lại, không đọc đáp án vàng vào prompt và không đụng test set. Mỗi câu được checkpoint ngay sau khi xong, nên có thể dừng và chạy tiếp khi hết quota.

```powershell
$env:PYTHONPATH="src"
$env:CORPUS_PATH="data\chunks\docx_legal_v1\all_legal_aware.jsonl"
$env:INDEX_PATH="output\embeddings\docx_t4_20261206_173353_43588f5c\bge_m3.pkl"
python scripts\run_generator_dev.py `
  --run output\diagnostics\docx_full_9f23cb `
  --output output\diagnostics\docx_nemotron_20261209_f98de17c `
  --profile output\diagnostics\docx_nemotron_20261209_f98de17c\profile.json `
  --resume --pause 4 --max-queries 40 --max-requests 48
```

Mỗi dòng predictions mới ghi thêm `response_model`, `response_id`, `finish_reason`, `usage` và `technical_error`. `--max-requests` giới hạn tổng request sinh (kể cả retry) trong một lần chạy. Rate limit 429 đọc `Retry-After`; nếu thời gian chờ vượt 120 giây thì dừng batch để giữ quota. Model lệch profile dừng ngay, không retry. `run.log` ghi quota trước/sau mỗi batch và mọi retry kèm HTTP status.

Khi đủ 95/95, script ghi `dev/metrics_dev.json` gồm outcome, trạng thái claim, tỉ lệ claim được chấp nhận, citation precision/recall/F1 so với baseline Qwen (giữ quy ước `n/a` khi cả hai phía không có trích dẫn) và latency. Nếu chưa đủ, hoặc còn dòng `technical_error`, script chỉ ghi `dev/progress.json` và dừng, không tạo metric. Dùng `--resume --retry-technical-errors` để bỏ riêng các dòng lỗi kỹ thuật và chạy lại chúng.

Nếu predictions và audit lệch số dòng sau khi crash, `--resume` tự đối chiếu theo `query_id`, bỏ dòng mồ côi và giữ nguyên các dòng đã hoàn tất.

**Trạng thái hiện tại:** dev dừng ở **50/95 câu**, đã checkpoint và đối chiếu ID. 50 dòng đầu không có metadata và dùng chính sách lỗi cũ; `dev/manifest.json` ghi rõ mốc thay đổi từ dòng 51. `evaluation.dev.status` là `incomplete`, `metrics` là `null`. Không có metric dev cho đến khi đủ 95/95. Test set để `TBD` vì chưa có baseline Qwen test trên máy. Endpoint free giới hạn 50 request/ngày; muốn chạy tiếp, dùng lại lệnh trên với `--resume` sau khi quota reset.

## Đánh giá Qwen baseline (chỉ local/Colab)

Qwen vẫn là baseline nghiên cứu nhưng không nằm trong serving:

- `output/diagnostics/docx_full_9f23cb/lock.json` và `profile.json`: run gốc.
- `output/diagnostics/docx_full_9f23cb/dev/*`: dự đoán, audit và metric Qwen.
- `scripts/run_colab_generation.py`, notebook Colab: sinh Qwen local/Colab.

Các script đánh giá nhận `--profile` để chọn đúng profile, không phụ thuộc profile phục vụ:

```powershell
# Tái lập baseline Qwen
python scripts\verify_serving.py replay `
  --run output\diagnostics\docx_full_9f23cb `
  --profile output\diagnostics\docx_full_9f23cb\profile.json

# So sánh generator với baseline Qwen trên một mẫu
python scripts\compare_substitute_dev.py `
  --run output\diagnostics\docx_full_9f23cb `
  --profile output\diagnostics\docx_nemotron_20261209_f98de17c\profile.json `
  --count 10 --output output\diagnostics\<run_id>
```

## Đối chiếu với run nghiên cứu

```powershell
$env:CORPUS_PATH = (Resolve-Path data/chunks/docx_legal_v1/all_legal_aware.jsonl).Path
$env:INDEX_PATH = (Resolve-Path output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl).Path
$reference = 'output/diagnostics/docx_full_9f23cb'
python scripts/verify_serving.py retrieve --run $reference
python scripts/verify_serving.py replay --run $reference --profile "$reference/profile.json"
python scripts/verify_serving.py live --run $reference --profile "$reference/profile.json"
```

Mỗi lệnh tạo thư mục mới trong `output/diagnostics` gồm config, commit, log và metrics. Retrieval đối chiếu chính xác thứ tự năm ID trên dev. Replay dùng đoạn gốc và đầu ra Qwen gốc để so sánh nguồn, câu trích, trạng thái từng nhận định và câu trả lời đã lọc. Chỉ dùng kết quả của run tương ứng khi báo cáo.

## Hạn chế

- Run Nemotron là exploratory: revision, quantization, chat template và decoding đều `TBD`.
- Endpoint free có thể đổi model ngầm, giới hạn request/ngày và ghi log prompt; chỉ dùng với dữ liệu luật công khai.
- Không có metric dev/test cho đến khi chạy đủ và không được suy rộng từ mẫu nhỏ.
- Kết quả từ model override hoặc Nemotron không tương đương run Qwen `docx_full_9f23cb`.
- Hệ thống không thay thế tư vấn pháp lý.
