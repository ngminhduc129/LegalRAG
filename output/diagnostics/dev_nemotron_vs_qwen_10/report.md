# So sánh generator thay thế trên dev (n=10)

- Model: `nvidia/nemotron-3-ultra-550b-a55b:free` (thay thế: True)
- Generator gốc trong profile: `Qwen/Qwen2.5-7B-Instruct`
- Git commit: `a8758584eda3294078629a4a1cdf2f886fc7002b`
- Mẫu: 10 câu, seed 42, phân tầng {'answered': 8, 'abstained': 1, 'invalid_json': 1}
- Đây là kiểm tra khả năng thay thế vận hành, không phải so sánh khoa học hai model.

## Biểu đồ

![Outcome](figures/outcomes.png)

![Trạng thái claim](figures/claim_status.png)

![Tỉ lệ claim được chấp nhận](figures/supported_rate_paired.png)

![Trùng trích dẫn](figures/citation_f1.png)

![Độ trễ](figures/latency.png)

## Outcome

| Outcome | Qwen | Nemotron |
|---|---:|---:|
| answered | 8 | 10 |
| abstained | 1 | 0 |
| invalid_json | 1 | 0 |

Số câu cùng outcome: **8/10**.

## Claim status

| Status | Qwen | Nemotron |
|---|---:|---:|
| automated_support | 8 | 8 |
| quote_unverified | 2 | 2 |
| wrong_document | 0 | 0 |
| needs_review | 2 | 2 |
| automated_contradiction | 0 | 0 |
| source_outside_context | 0 | 0 |
| invalid_claim | 0 | 0 |

- Tổng claim: Qwen 12, Nemotron 12.
- Tỉ lệ được chấp nhận: Qwen 66.7%, Nemotron 66.7%.

## Trích dẫn so với Qwen

- Micro precision: 0.75
- Micro recall: 0.75
- Micro F1: 0.75
- Macro F1: 0.6666666666666666 (8 câu xác định, 2 câu bỏ trống hai phía)

## Độ trễ (Nemotron)

- p50: 6018.6 ms
- p95: 14224.8 ms
- mean: 6475 ms

## Từng câu

| Query | Qwen | Nemotron | Claim Qwen | Claim Nemotron | Citation F1 | Latency (ms) |
|---|---|---|---:|---:|---:|---:|
| gold_labor_code_2019_0004 | answered | answered | 2 | 1 | 1.00 | 6892 |
| gold_labor_code_2019_0015 | answered | answered | 1 | 1 | 1.00 | 6748 |
| gold_labor_code_2019_0016 | answered | answered | 1 | 1 | 1.00 | 3733 |
| gold_labor_code_2019_0022 | answered | answered | 1 | 1 | n/a | 3097 |
| gold_labor_code_2019_0035 | answered | answered | 1 | 1 | 1.00 | 4170 |
| gold_labor_code_2019_0039 | answered | answered | 2 | 1 | 0.67 | 4019 |
| gold_labor_code_2019_0044 | answered | answered | 2 | 2 | 0.00 | 6019 |
| gold_labor_code_2019_0055 | answered | answered | 2 | 1 | 0.67 | 7288 |
| gold_nd_12_2022_0258 | invalid_json | answered | 0 | 1 | 0.00 | 14225 |
| gold_tt_19_2021_0347 | abstained | answered | 0 | 2 | n/a | 8556 |

## Hạn chế

- Mẫu nhỏ, chọn phân tầng theo outcome Qwen; chỉ mô tả, không suy rộng cho toàn dev.
- Vì phân tầng theo outcome Qwen, tỉ lệ cùng outcome không phải ước lượng không chệch cho toàn dev.
- Model thay thế khác kiến trúc, quantization và phần cứng; không kết luận model nào tốt hơn.
- Endpoint free có revision/quantization `TBD`, có thể đổi weights hoặc giới hạn tốc độ.
- Citation F1 so sánh tập chunk được grounding chấp nhận; `n/a` khi cả hai phía không có trích dẫn nào.
- `supported_rate` là proxy theo grounding tự động, không thay thế đánh giá của người.
- Lần chạy dùng working tree tại commit `a8758584eda3294078629a4a1cdf2f886fc7002b` cộng script so sánh trong PR này; logic sinh và kiểm chứng lấy từ module serving đóng băng.
