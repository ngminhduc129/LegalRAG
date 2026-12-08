# Phục vụ run DOCX đã khóa bằng Docker

Chạy các lệnh PowerShell từ gốc repo với Docker Desktop ở chế độ Linux containers. Image chỉ chứa mã phục vụ, cấu hình suy luận và thư viện CPU. Bộ chunks DOCX và index BGE trong `.env.example` là hai tệp đầu vào. Index được phân phối cùng artifact embedding của run, cần đặt tại đường dẫn cấu hình trên máy triển khai.

Sơ đồ luồng end-to-end: [system_flow.md](system_flow.md).

## Khởi động

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose build api
docker compose run --rm prepare
docker compose up -d api
Invoke-RestMethod http://127.0.0.1:8000/health/ready
```

Trong `.env`, điền `QWEN_BASE_URL` đến endpoint chat completions tương thích OpenAI, gồm tiền tố như `/v1`. Dùng `host.docker.internal` nếu Qwen chạy trên máy chủ Docker Desktop. Điền `QWEN_API_KEY` khi nhà cung cấp yêu cầu. Endpoint phải liệt kê model trong `GET /models` dưới đúng tên `Qwen/Qwen2.5-7B-Instruct`. Quyền truy cập endpoint này bao gồm việc gửi câu hỏi và năm đoạn luật được truy hồi. Sau khi sửa môi trường, chạy lại `docker compose up -d api`.

Job `prepare` kiểm tra checksum corpus và index, đối chiếu danh sách chunk, tải các tệp mô hình đúng revision và kiểm tra nội dung với Git blob ID hoặc SHA-256 từ Hugging Face. API đọc cùng volume ở chế độ chỉ đọc, kiểm tra lại khi khởi động và nạp mô hình một lần. `/health/live` kiểm tra tiến trình. `/health/ready` báo riêng trạng thái pipeline cục bộ và Qwen. Khi một thành phần cục bộ lỗi, xem `docker compose logs api`.

## Gọi API

```powershell
$body = @{question='Người lao động cần báo trước bao lâu khi nghỉ việc?'} | ConvertTo-Json
$params = @{Method='Post'; ContentType='application/json; charset=utf-8'; Body=[Text.Encoding]::UTF8.GetBytes($body)}
Invoke-RestMethod http://127.0.0.1:8000/v1/retrieve @params
Invoke-RestMethod http://127.0.0.1:8000/v1/answer @params
```

`hits` trả thứ tự và điểm của năm đoạn. `word_start` và `word_end` xác định tệp, phần, đoạn và trang vật lý của Word. `claims` trong câu trả lời chỉ gồm nhận định vượt kiểm tra nguồn, câu trích và NLI. Mỗi nhận định có `location.validity` để hiển thị hiệu lực ngay cạnh câu trả lời. `/v1/answer` cũng trả `sources` gồm chính năm đoạn đã truy xuất, điểm và nội dung, để giao diện hiển thị nguồn mà không gọi lại retrieval. `status` phân biệt `answered`, `insufficient_evidence` và `invalid_json`. Khi dịch vụ Qwen lỗi, HTTP trả 502, 503 hoặc 504. Hệ thống hỗ trợ tra cứu và cần người có chuyên môn thẩm định trước khi áp dụng vào vụ việc.

## Giao diện chat

Mở `http://127.0.0.1:8000/ui/` sau khi API sẵn sàng. Giao diện là HTML/CSS/JS tĩnh nằm trong `src/legal_rag/serving/static/`, được FastAPI phục vụ tại `/ui`; `GET /` chuyển hướng sang `/ui/`. Không cần bước build hay dịch vụ frontend riêng, và không dùng CDN nên chạy được trong mạng offline của container.

Giao diện gọi `/health/ready` khi tải trang để hiện trạng thái pipeline và cảnh báo khi `qwen.substitute` là `true`. Mỗi câu hỏi gửi độc lập tới `/v1/answer`; lịch sử chỉ nằm ở trình duyệt. Câu trả lời hiển thị badge `status`, nội dung đã lọc, thẻ trích dẫn kèm Điều/Khoản/Điểm, trang và badge hiệu lực, cùng panel `sources` gập mở. Nút “Cuộc trò chuyện mới” xoá nội dung trên trang, không gửi dữ liệu đi đâu.

Các trạng thái hiệu lực chưa xác minh hiển thị màu xám “Chưa xác minh”, không tự nhận là còn hiệu lực. Khi model thay thế đang bật, banner cảnh báo rằng kết quả không tương đương run nghiên cứu.

## Smoke test với model thay thế (không tương đương run gốc)

Khi chưa có endpoint phục vụ đúng `Qwen/Qwen2.5-7B-Instruct`, có thể kiểm tra toàn tuyến API → Qwen → grounding bằng một model khác. Thêm vào `.env`:

```powershell
QWEN_MODEL_ID=nvidia/nemotron-3-ultra-550b-a55b:free
QWEN_DISABLE_REASONING=1
```

`QWEN_MODEL_ID` thay id model gửi tới endpoint. `QWEN_DISABLE_REASONING=1` gửi thêm `reasoning: {"enabled": false}`, cần cho các model free dạng reasoning để nội dung không bị chiếm hết bởi token suy luận. Mặc định cả hai để trống thì payload giữ nguyên như run khóa; `profile.json` không bị sửa.

Kết quả từ model thay thế chỉ dùng để kiểm tra wiring, health và định dạng phản hồi. Không dùng để kết luận tương đương với run `docx_full_9f23cb` (Qwen2.5-7B-Instruct NF4 trên T4). `/health/ready` ghi `substitute: true` và `profile_model` để phân biệt. Endpoint free có thể ghi log prompt; chỉ dùng với dữ liệu luật công khai.

Để so sánh trực tiếp trên dev, script `scripts/compare_substitute_dev.py` giữ nguyên corpus, index, retriever, top-5, prompt và luật grounding, chỉ đổi generator. Nó chọn mẫu phân tầng theo outcome Qwen đã lưu, ghi `sample.json` trước khi gọi model, rồi lưu `per_query.jsonl`, `metrics.json` và `report.md`. Script không đọc đáp án vàng vào prompt.

```powershell
$env:CORPUS_PATH="data\chunks\docx_legal_v1\all_legal_aware.jsonl"
$env:INDEX_PATH="output\embeddings\docx_t4_20261206_173353_43588f5c\bge_m3.pkl"
python scripts\compare_substitute_dev.py --count 10 --output output\diagnostics\dev_nemotron_vs_qwen_10
python scripts\plot_substitute_dev.py --run output\diagnostics\dev_nemotron_vs_qwen_10 --output output\diagnostics\dev_nemotron_vs_qwen_10\figures
python scripts\publish_substitute_report.py --run output\diagnostics\dev_nemotron_vs_qwen_10 --output reports\audits\dev_nemotron_vs_qwen_10
```

Báo cáo mẫu 10 câu nằm ở `reports/audits/dev_nemotron_vs_qwen_10/`. Đây là mẫu minh hoạ, không phải ước lượng cho toàn dev. Có thể dựng lại metric và báo cáo từ `per_query.jsonl` mà không gọi lại API bằng `--recompute`. Endpoint free giới hạn số request mỗi ngày, nên chạy mẫu lớn cần chia nhiều ngày hoặc dùng endpoint trả phí.

## Đối chiếu với run nghiên cứu

Cài thư viện kiểm thử và suy luận CPU trong môi trường Python của repo. Lệnh `replay` dùng cache mô hình trên máy chạy script. Trên một máy mới, dùng các biến dưới đây rồi chạy `python -m legal_rag.serving.runtime` một lần để chuẩn bị cache đó. Các đường dẫn host có thể khác đường dẫn mount trong container.

```powershell
$env:CORPUS_PATH = (Resolve-Path data/chunks/docx_legal_v1/all_legal_aware.jsonl).Path
$env:INDEX_PATH = (Resolve-Path output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3.pkl).Path
$reference = 'output/diagnostics/docx_full_9f23cb'
python scripts/verify_serving.py retrieve --run $reference
python scripts/verify_serving.py replay --run $reference
python scripts/verify_serving.py live --run $reference
```

Mỗi lệnh tạo thư mục mới trong `output/diagnostics` gồm config, commit, log và metrics. Retrieval đối chiếu chính xác thứ tự năm ID trên dev. Replay dùng đoạn gốc và đầu ra Qwen gốc để so sánh nguồn, câu trích, trạng thái từng nhận định và câu trả lời đã lọc. Smoke test cuối gọi Qwen thật. Chỉ dùng kết quả của run tương ứng khi báo cáo.

Run nghiên cứu dùng Qwen NF4 double quant và FP16 trên Tesla T4. API yêu cầu greedy decoding bằng temperature 0, mức tối đa 512 token và seed đã khóa. Readiness ghi metadata do endpoint công bố. Giá trị `TBD` cần được xác minh với nhà vận hành Qwen trước khi kết luận tương đương.

## Đổi run hoặc quay lại

Giữ mỗi bộ corpus, index, gói cấu hình, checksum model và image theo run riêng. Để triển khai run mới, tạo profile từ lock bằng `legal_rag.serving.profile.from_lock`, kiểm tra prompt, revision, giới hạn token và chính sách ngữ cảnh với runner của run đó, rồi build image có tag mới. Đặt đường dẫn artifact tương ứng trong `.env`, chạy `prepare` và nghiệm thu dev. Để quay lại, chọn phiên bản Compose có tag image trước đó, khôi phục cặp đường dẫn cũ, chạy `docker compose run --rm prepare` rồi `docker compose up -d --force-recreate api`. Để cập nhật nguồn DOCX, chạy bước Word trên Windows với run ID mới trước khi tạo index.
