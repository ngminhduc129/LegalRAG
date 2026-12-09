# Sơ đồ luồng hệ thống

![Sơ đồ luồng hệ thống](system_flow.png)

Sơ đồ PNG/SVG được sinh lại bằng:

```powershell
python scripts\plot_system_flow.py --output docs
```

Chi tiết tệp nào đọc/ghi tệp nào: [data_flow.md](data_flow.md).

## Mermaid

```mermaid
flowchart LR
    subgraph offline["A. Xây dựng artifact (offline)"]
        A1["Văn bản DOCX"] --> A2["Parse + chunk<br/>Điều / Khoản / Điểm"]
        A2 --> A3["corpus.jsonl<br/>chunk pháp lý"]
        A3 --> A4["BGE-M3 embeddings"]
        A4 --> A5["bge.pkl + lock.json<br/>SHA-256 corpus/index"]
    end

    subgraph boot["B. Khởi động API"]
        S1["Nạp artifact<br/>kiểm tra SHA-256<br/>nạp BGE-M3 + NLI"] --> S2["/health/ready<br/>components + generator<br/>run_mode · reproducible"]
        S2 --> S3["exploratory / override<br/>cảnh báo trên UI"]
    end
    A5 -. "đối chiếu checksum" .-> S1

    subgraph query["C. Truy vấn"]
        U["Người dùng"] --> UI["UI /ui"]
        UI --> API["FastAPI<br/>/v1/answer<br/>/v1/retrieve"]
        API --> E["BGE-M3<br/>encode câu hỏi"]
        E --> R["Cosine top-5<br/>trên bge.pkl"]
        R --> C["Dựng context S1–S5<br/>nội dung + metadata<br/>+ hiệu lực"]
    end

    subgraph grounding["D. Sinh câu trả lời & kiểm chứng"]
        C --> G["OpenRouter<br/>Nemotron exploratory"]
        G --> D["Grounding<br/>source S1–S5<br/>document_id · quote"]
        D --> N["NLI mDeBERTa<br/>entailment ≥ 0.8"]
        N --> O["Câu trả lời<br/>claim automated_support<br/>+ trích dẫn + hiệu lực"]
        O --> UI2["UI /ui hiển thị<br/>citations · nguồn · cảnh báo"]
        G -. "JSON lỗi" .-> X["invalid_json"]
        N -. "không claim đạt" .-> I["insufficient_evidence"]
    end
```

## Các giai đoạn

### A. Xây dựng artifact (offline)

Văn bản DOCX được parse và chunk theo cấu trúc pháp lý (Chương/Mục/Điều/Khoản/Điểm). Kết quả là `corpus.jsonl`, mỗi chunk giữ `document_id`, số hiệu, Điều/Khoản/Điểm, trang và trạng thái hiệu lực. BGE-M3 mã hoá toàn bộ chunk thành ma trận vector chuẩn hoá trong `bge.pkl`. `lock.json` ghi SHA-256 của corpus, index, prompt và revision model để tái lập.

### B. Khởi động API

Khi container khởi động, API kiểm tra SHA-256 của corpus và index trước khi nạp, sau đó nạp BGE-M3 và NLI vào bộ nhớ. `/health/live` kiểm tra tiến trình; `/health/ready` trả trạng thái từng thành phần, `run_id`, `run_mode`, `reproducible` và thông tin generator. Với run `docx_nemotron_20261209_f98de17c`, `run_mode` là `exploratory` và `reproducible` là `false`, nên UI luôn hiện cảnh báo. Nếu `GENERATOR_MODEL_ID` khác `generator` trong profile, response ghi thêm `substitute: true`.

### C. Truy vấn

UI gửi câu hỏi tới `POST /v1/answer`. API dùng chính BGE-M3 để mã hoá câu hỏi, tính cosine với `bge.pkl`, giữ top-5 theo `top_k` đóng băng. Context được dựng từ đúng 5 chunk đó, kèm mã nguồn `S1`–`S5`, `document_id`, Điều/Khoản/Điểm và trạng thái hiệu lực. `POST /v1/retrieve` dừng ở bước này và trả thẳng 5 hit.

### D. Sinh câu trả lời và kiểm chứng

Generator nhận prompt đóng băng và context, trả JSON gồm tối đa ba claim. Grounding kiểm tra từng claim:

1. `source` phải nằm trong `S1`–`S5`.
2. `document_id` phải khớp chunk được trích.
3. `quote` phải xuất hiện nguyên văn trong nội dung chunk.
4. NLI mDeBERTa chấm cặp `quote`–`text`; chỉ claim đạt `entailment` với ngưỡng `0.8` mới được coi là `automated_support`.

Chỉ các claim đạt mới được đưa vào câu trả lời, kèm trích dẫn và badge hiệu lực. Nếu JSON không parse được, trạng thái là `invalid_json`; nếu không claim nào đạt, trạng thái là `insufficient_evidence`.

## Ràng buộc đang áp dụng

- `top_k = 5`, `max_new_tokens = 512`, `semantic_threshold = 0.8`, `seed = 42`, temperature `0`.
- Corpus và index bị khoá bằng SHA-256; mọi thay đổi phải tạo run mới.
- Câu trả lời chỉ được dẫn các nguồn có trong context đã retrieve.
- Trạng thái hiệu lực chưa xác minh hiển thị “Chưa xác minh”, không tự nhận còn hiệu lực.
- Run Nemotron exploratory không tái lập được vì endpoint free không pin revision/quantization/decoding.
- Qwen2.5-7B-Instruct NF4 trên T4 chỉ còn là baseline đánh giá local/Colab, không nằm trong đường phục vụ.
