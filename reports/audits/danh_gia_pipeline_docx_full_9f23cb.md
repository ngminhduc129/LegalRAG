# Đánh giá pipeline LegalRAG trên corpus DOCX

Lượt đánh giá `docx_full_9f23cb`. Pipeline chính dùng BGE-M3 dense top 5, Qwen2.5-7B-Instruct NF4 và kiểm tra từng nhận định bằng đối chiếu nguồn, đoạn trích nguyên văn và NLI.

## Phạm vi kết luận

- **Truy xuất.** Trên dev viết lại, BGE-M3 đạt 81/95 Hit@5. Một hit chỉ yêu cầu đúng văn bản và Điều. Độ đủ của Khoản, Điểm, điều kiện và ngoại lệ trong top 5 chưa được chấm độc lập. BGE-M3 là cấu hình đã khóa để chạy generation. So sánh ghép cặp chưa chứng minh BGE-M3 vượt BM25 hoặc RRF.
- **Chất lượng câu trả lời.** Trên 95 câu dev, 39 câu còn ít nhất một nhận định qua bộ lọc; 29 câu còn nhận định qua lọc từ đúng Điều gold. Hai tỷ lệ này đo hai mức kiểm tra nguồn. Độ đúng và đủ của toàn bộ câu trả lời vẫn chưa được chấm.
- **Hiệu lực pháp lý.** Cả 5.439 chunk trong index có trạng thái `unknown`. Dữ liệu hiện có chưa cho phép hệ thống xác định điều khoản còn hiệu lực khi áp dụng cho một vụ việc. Số cảnh báo bằng 0 không cung cấp bằng chứng về độ an toàn.
- **Test và khả năng kiểm toán.** Cả 300 câu test nhắc số Điều và tập này đã được dùng trong lịch sử. Có bảng xếp hạng retrieval và log tổng hợp generation; ZIP chứa dự đoán và audit theo câu của test chưa được lưu về máy. Chỉ số đầu cuối theo câu của test còn TBD.

## Kết quả theo tập

| Tập | Vai trò | Retrieval | Generation và trích dẫn |
|---|---|---|---|
| Dev viết lại, 95 câu | Chẩn đoán; không nhắc số Điều | Bảng theo retriever bên dưới | Đã đo |
| 50 lao động + 50 ngoài lĩnh vực | Đánh giá phạm vi; chạy Qwen cho mọi câu | Hit@5 lao động 46/50 | 27/100 câu có nhận định qua kiểm tra |
| Test gốc, 300 câu | Đánh giá mô tả trên tập đã dùng; 300/300 câu nhắc số Điều | Đã đo | Đã kiểm tra đủ 300 câu; log có số liệu theo nhận định |

## DOCX, phân cấp và embedding

Manifest ghi 22 văn bản, 24 tệp nguồn theo danh mục và 5,527 bản ghi chunk. Có 5,439 chunk đủ điều kiện truy xuất; 88 bản ghi còn lại nằm ngoài index. Trang nguồn theo phân trang vật lý của Word. Văn bản có khoảng trống trong dãy số Điều theo parser: 0. Khoảng trống cần đối chiếu bản gốc để xác định nguyên nhân. [run_manifest.json](../../data/chunks/docx_legal_v1/run_manifest.json)

Phân bố loại chunk đủ điều kiện: point 2645, clause 1927, clause_intro 682, article_intro 160, preamble 22, chapter_intro 3.

| Model | Vector × chiều | Khoảng chuẩn L2 | Giới hạn token | Chunk đã chia | Tổng passage đã nhúng |
|---|---|---|---|---|---|
| minilm | 5439 × 384 | 0.99999994–1.00000012 | 256 | 75 | 5845 |
| bge_m3 | 5439 × 1024 | 0.99999988–1.00000012 | 512 | 14 | 5605 |

Cả hai bộ index đã qua kiểm tra thứ tự ID, số chiều, phần tử hữu hạn và chuẩn L2 với sai số 1e-5. Chunk dài được chia thành passage, sau đó lấy trung bình các vector chuẩn hóa rồi chuẩn hóa lần cuối. Phần nội dung gốc vẫn được đưa vào prompt khi chunk được truy xuất. [dev_retrieval_metrics.json](../../output/embeddings/docx_t4_20261206_173353_43588f5c/dev_retrieval_metrics.json) · [config.json](../../output/embeddings/docx_t4_20261206_173353_43588f5c/config.json)

## Retrieval trên dev

![Hit@k của bốn retriever trên 95 câu dev viết lại](figures/docx_full_9f23cb/retrieval-dev.png)

| Retriever | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR@10 | Sai VB @5 | Đúng VB, sai Điều @5 |
|---|---|---|---|---|---|---|---|
| minilm | 29/95 (30.5%, KTC 95% 22.2–40.4%) | 50/95 (52.6%, KTC 95% 42.7–62.4%) | 57/95 (60.0%, KTC 95% 49.9–69.3%) | 69/95 (72.6%, KTC 95% 62.9–80.6%) | 0.4295 | 6 | 32 |
| bge_m3 | 57/95 (60.0%, KTC 95% 49.9–69.3%) | 72/95 (75.8%, KTC 95% 66.3–83.3%) | 81/95 (85.3%, KTC 95% 76.8–91.0%) | 89/95 (93.7%, KTC 95% 86.9–97.1%) | 0.7045 | 2 | 12 |
| bm25 | 46/95 (48.4%, KTC 95% 38.6–58.3%) | 62/95 (65.3%, KTC 95% 55.3–74.1%) | 71/95 (74.7%, KTC 95% 65.2–82.4%) | 83/95 (87.4%, KTC 95% 79.2–92.6%) | 0.5909 | 2 | 22 |
| rrf | 54/95 (56.8%, KTC 95% 46.8–66.3%) | 71/95 (74.7%, KTC 95% 65.2–82.4%) | 82/95 (86.3%, KTC 95% 78.0–91.8%) | 89/95 (93.7%, KTC 95% 86.9–97.1%) | 0.6823 | 3 | 10 |

McNemar chính xác, Hit@5 trên cùng 95 câu: chỉ MiniLM đúng 7, chỉ BGE-M3 đúng 31, p = 0.0001162. Hit yêu cầu đúng cặp văn bản và Điều. Các khoảng tin cậy cho tỷ lệ theo câu dùng Wilson 95%. [bge_m3_dev_top10.json](../../output/embeddings/docx_t4_20261206_173353_43588f5c/bge_m3_dev_top10.json) · [minilm_dev_top10.json](../../output/embeddings/docx_t4_20261206_173353_43588f5c/minilm_dev_top10.json)

## Phạm vi, từ chối và chất lượng trích dẫn

![Từ chối đúng và từ chối nhầm theo ngưỡng điểm top-1](figures/docx_full_9f23cb/threshold-scope.png)

| Tập 50 câu | Top-1 nhỏ nhất | P25 | Trung vị | P75 | Lớn nhất |
|---|---|---|---|---|---|
| labor | 0.536 | 0.654 | 0.700 | 0.732 | 0.770 |
| outside | 0.354 | 0.432 | 0.484 | 0.531 | 0.626 |

Hit@1/3/5/10 trên 50 câu lao động lần lượt là 38/50, 44/50, 46/50, 49/50. Với 50 câu ngoài, gold rỗng nên Hit@k bằng 0 theo định nghĩa. [metrics.json](../../output/diagnostics/scope_abc_4229c317/metrics.json)

| Ngưỡng (từ chối nếu điểm < ngưỡng) | Từ chối đúng ngoài lĩnh vực | Từ chối nhầm lao động |
|---|---|---|
| 0.525 | 35/50 (70.0%, KTC 95% 56.2–80.9%) | 0/50 (0.0%, KTC 95% 0.0–7.1%) |
| 0.575 | 45/50 (90.0%, KTC 95% 78.6–95.7%) | 1/50 (2.0%, KTC 95% 0.4–10.5%) |
| 0.6 | 47/50 (94.0%, KTC 95% 83.8–97.9%) | 4/50 (8.0%, KTC 95% 3.2–18.8%) |
| 0.625 | 49/50 (98.0%, KTC 95% 89.5–99.6%) | 6/50 (12.0%, KTC 95% 5.6–23.8%) |
| 0.65 | 50/50 (100.0%, KTC 95% 92.9–100.0%) | 12/50 (24.0%, KTC 95% 14.3–37.4%) |

Ngưỡng 0,575 được xem xét và đo trên cùng 100 câu, với 50 câu lao động có gold thuộc một văn bản. Kết quả 90%/2% chỉ mô tả mẫu khảo sát. Chưa có tập độc lập để ước lượng mức khái quát hay độ lạc quan do chọn ngưỡng. Các lượt chạy Qwen dùng top 5 trực tiếp. [thresholds.json](../../output/diagnostics/scope_abc_4229c317/thresholds.json)

| Nhóm | Tràn ngữ cảnh | JSON lỗi | Qwen từ chối | Qwen có trả lời | Còn nhận định có căn cứ |
|---|---|---|---|---|---|
| Lao động | 0/50 (0.0%, KTC 95% 0.0–7.1%) | 4/50 (8.0%, KTC 95% 3.2–18.8%) | 5/50 (10.0%, KTC 95% 4.3–21.4%) | 41/50 (82.0%, KTC 95% 69.2–90.2%) | 27/50 (54.0%, KTC 95% 40.4–67.0%) |
| Ngoài lĩnh vực | 15/50 (30.0%, KTC 95% 19.1–43.8%) | 0/50 (0.0%, KTC 95% 0.0–7.1%) | 33/50 (66.0%, KTC 95% 52.2–77.6%) | 2/50 (4.0%, KTC 95% 1.1–13.5%) | 0/50 (0.0%, KTC 95% 0.0–7.1%) |

Tỷ lệ từ chối chủ động trên toàn bộ đầu vào ngoài lĩnh vực là **33/50 (66%)**. Có 15 lỗi tràn ngữ cảnh và 2 câu Qwen trả lời (O36, O45). Cả bốn nhận định ở hai câu này bị gắn `needs_review`; chưa có nhãn thủ công kết luận chúng sai sự thật. Tỷ lệ 33/35 (94,3%) chỉ áp dụng cho những câu đến được Qwen. [scope_predictions.jsonl](../../output/diagnostics/scope_abc_4229c317/results/scope_predictions.jsonl)

| Tập | Đúng văn bản của nguồn đã chọn | Khớp nguyên văn ≥6 từ | NLI hỗ trợ | NLI mâu thuẫn | NLI chưa kết luận |
|---|---|---|---|---|---|
| 50+50 | 62/65 | 49/65 | 31/65 | 3/65 | 15/65 |

Kiểm tra đúng văn bản đối chiếu với mã văn bản của chunk được dẫn. NLI đối chiếu quote với claim ở ngưỡng 0,80. Mức hỗ trợ tự động chưa xác nhận việc trả lời đủ ý hay đúng trọng tâm. [scope_citation_audit.jsonl](../../output/diagnostics/scope_abc_4229c317/results/scope_citation_audit.jsonl)

Các mẫu số theo nhận định là 65 (bộ 50+50), 116 (dev) và 343 (test). Mẫu số theo câu tương ứng là 100, 95 và 300. Một câu có thể sinh nhiều nhận định. Quote phải xuất hiện nguyên văn trong nguồn và dài ít nhất sáu từ, nhưng phép đo này chỉ kiểm tra trùng văn bản. NLI xét quote–claim với giới hạn 512 token; chưa đo tần suất cắt đầu vào hay hiệu chỉnh ngưỡng 0,80 bằng nhãn người chấm. Suy luận từ quote không kiểm tra độ đầy đủ của câu trả lời so với đáp án.

## Truy vết lỗi

- **L04** · `nd_283_2026_điều_15_2_a_point` · `wrong_document`. Qwen sinh “Phòng nhân sự không có quyền giữ bằng đại học bản gốc của người lao động suốt thời gian làm việc.”.

- **L02** · `nd_337_2025_điều_8_3_none_clause` · `quote_unverified`. Qwen sinh “Hợp đồng lao động điện tử có giá trị tương đương hợp đồng lao động bằng văn bản giấy khi đáp ứng các điều kiện theo quy định của pháp luật về giao dịch điện tử.”.

- **L08** · `nd_12_2022_điều_10_2_a_point` · `automated_contradiction`. Qwen sinh “Công ty không được yêu cầu thử thêm lần nữa cho chính công việc đó.”.

Trong L02, nhận định rớt kiểm tra quote dẫn chunk cấp Khoản và một nhận định khác vẫn qua NLI. L04 sai mã văn bản. Ở L08, bộ lọc loại nhận định được NLI đánh dấu mâu thuẫn và giữ nhận định khác. Những nhãn này định vị bước xảy ra lỗi; để quy nguyên nhân cho việc thiếu câu dẫn của Khoản, cần kiểm tra nguồn Word và so cùng câu với và không có câu dẫn đúng.

Các chunk xuất hiện thường xuyên nhất trong top 5 của 15 câu tràn ngữ cảnh (số lần cùng xuất hiện, chưa chứng minh nguyên nhân riêng lẻ): `tt_11_2020_điều_3_4_none_clause` (15), `nd_135_2020_điều_9_none_none_article_intro` (4), `labor_code_2019_điều_107_3_d_point` (3), `nd_10_2024_điều_36_2_c_point` (3), `nd_152_2020_điều_17_2_none_clause` (3).

Trên bộ 50+50, có 0/100 câu giữ nhận định từ văn bản được gắn nhãn hết hiệu lực. Số câu có cảnh báo hết hiệu lực trong đầu ra được giữ: 0/100. Nhãn hiệu lực lấy từ metadata corpus.

## Đối chiếu trực tiếp với nguồn Word

Đã xác minh SHA-256 của từng tệp DOCX so với manifest, sau đó đối chiếu nội dung và vị trí đoạn trong bản trích xuất Word. Trong 5527 chunk có 0 chunk rỗng, 0 ID trùng, 0 thiếu mốc Word và 0 có mốc không tìm thấy. 5469 chunk khớp chuỗi nguyên văn trong phạm vi đoạn sau chuẩn hóa NFC, khoảng trắng và soft hyphen; 56 cần đối chiếu chi tiết, 2 trải qua hai phần tệp. Với 4782 nhãn Khoản hoặc Điểm có thể đọc độc lập ở đầu một đoạn, 0 nhãn khác metadata. Phép đối chiếu này không bao phủ mọi nhãn ngầm và không chứng minh mọi đoạn nguồn đều đã được chunk.

Trong 19193 đoạn lưu trong bản trích Word, 998 đoạn có chữ nằm ngoài mọi khoảng paragraph_start–paragraph_end. Trong số đó 700 bắt đầu bằng nhãn Chương/Mục/Điều/Phần/Phụ lục, 298 có dạng khác, gồm cả tên chương. Đây là danh sách cần phân loại để kết luận đoạn nào bị mất khi làm sạch. [docx_check.json](../../output/diagnostics/docx_full_9f23cb/docx_check.json)

Có 0 ID cha trỏ tới chunk không tồn tại và 113 liên kết sang văn bản hoặc Điều khác. Ví dụ: `labor_code_2019_điều_3_none_none_article_intro`. Chế độ point_only trong lần đánh giá không nối nội dung từ parent_id. [docx_check.json](../../output/diagnostics/docx_full_9f23cb/docx_check.json)

Điều 21 Nghị định 10: đoạn Word 261 mở Khoản 4, đoạn 262 mở Điểm a. ID hiện tại là `nd_10_2024_điều_21_4_a_point`; bản OCR lịch sử gắn cùng nội dung vào Khoản 3. [chunks.jsonl](../../output/diagnostics/word_all_fde36ea8e2/chunks.jsonl)

## Kiểm tra tokenizer và so sánh ghép cặp trên dev

| Tokenizer | p50 token | p95 token | Dài nhất | Vượt giới hạn đầu vào |
|---|---|---|---|---|
| mini | 64 | 158 | 74907 | 75 |
| bge | 64 | 158 | 74907 | 14 |

BM25 dùng underthesea 9.5.0, NFC, k1=1,5 và b=0,75. RRF dùng hằng số 60 và tối đa 50 ứng viên từ mỗi nhánh. BGE-M3 mã hóa câu hỏi trên Tesla T4. [retrieval.json](../../output/diagnostics/docx_full_9f23cb/retrieval.json)

| A | B | Chỉ A hit@5 | Chỉ B hit@5 | McNemar chính xác, p | p sau Bonferroni |
|---|---|---|---|---|---|
| minilm | bge_m3 | 7 | 31 | 0.00011617 | 0.000697002 |
| minilm | bm25 | 7 | 21 | 0.012541 | 0.0752457 |
| minilm | rrf | 3 | 28 | 4.6492e-06 | 2.7895e-05 |
| bge_m3 | bm25 | 16 | 6 | 0.052479 | 0.314873 |
| bge_m3 | rrf | 5 | 6 | 1 | 1 |
| bm25 | rrf | 1 | 12 | 0.003418 | 0.0205078 |

Với sáu cặp và mức sai số gia đình 5%, ngưỡng Bonferroni cho p thô là 0,00833. Ba chênh lệch Hit@5 còn ý nghĩa trên dev: BGE-M3 cao hơn MiniLM, RRF cao hơn MiniLM và RRF cao hơn BM25. MiniLM–BM25 không còn đạt ngưỡng. Với BGE-M3–RRF, chỉ dense trúng 5 câu, chỉ RRF trúng 6 câu; p = 1 chưa chứng minh hai phương pháp tương đương.

## Test gốc và generation trên cấu hình khóa

| Retriever | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR@10 | Sai VB @5 | Đúng VB, sai Điều @5 |
|---|---|---|---|---|---|---|---|
| BGE-M3, test | 267/300 (89.0%, KTC 95% 85.0–92.1%) | 279/300 (93.0%, KTC 95% 89.5–95.4%) | 283/300 (94.3%, KTC 95% 91.1–96.4%) | 292/300 (97.3%, KTC 95% 94.8–98.6%) | 0.9150 | 2 | 15 |

Trong test, 300/300 câu nhắc số Điều ngay trong câu hỏi (cùng biểu thức nhận dạng của loader QA). Dev viết lại và test không trùng ID hay nguyên văn câu hỏi sau chuẩn hóa chữ thường và khoảng trắng. Gold được dùng để chấm sau retrieval. Hit@5 = 94,3% là kết quả quan sát trên tập có gợi ý số Điều. Dev và test gồm các câu khác nhau; chưa có phép thử ghép cặp cùng câu có/bỏ số Điều để tách riêng tác động của gợi ý này. BM25 chưa được đo trên test DOCX, nên chưa biết retriever nào hưởng lợi nhiều hơn.

### dev · Qwen và kiểm tra trích dẫn

| Chỉ số theo câu | Số câu, tỷ lệ và KTC 95% |
|---|---|
| Tràn ngữ cảnh | 0/95 (0.0%, KTC 95% 0.0–3.9%) |
| JSON lỗi | 12/95 (12.6%, KTC 95% 7.4–20.8%) |
| Qwen từ chối | 13/95 (13.7%, KTC 95% 8.2–22.0%) |
| Qwen có câu trả lời | 70/95 (73.7%, KTC 95% 64.0–81.5%) |
| Còn ít nhất một nhận định có căn cứ | 39/95 (41.1%, KTC 95% 31.7–51.1%) |
| Có nhận định giữ lại dẫn nguồn hết hiệu lực | 0/95 (0.0%, KTC 95% 0.0–3.9%) |
| Đầu ra có cảnh báo hết hiệu lực | 0/95 (0.0%, KTC 95% 0.0–3.9%) |

| Tập | Đúng mã văn bản | Khớp quote | NLI hỗ trợ | NLI mâu thuẫn | NLI chưa kết luận |
|---|---|---|---|---|---|
| dev | 93/116 | 67/116 | 49/116 | 1/116 | 17/116 |

T4: 1064.0 giây cho cả split, gồm nạp model, sinh và NLI; bình quân phân bổ 11.20 giây/câu. VRAM đỉnh do PyTorch cấp phát 7.18 GiB. [dev_predictions.jsonl](../../output/diagnostics/docx_full_9f23cb/dev/dev_predictions.jsonl) · [dev_citation_audit.jsonl](../../output/diagnostics/docx_full_9f23cb/dev/dev_citation_audit.jsonl) · [timing_dev.json](../../output/diagnostics/docx_full_9f23cb/dev/timing_dev.json)

## Hai rủi ro khi dùng câu trả lời

Trong bộ 50+50, chunk dưới đây xuất hiện trong top 5 của 15/50 câu ngoài lĩnh vực và 0/50 câu lao động. Cả 15 lần đều tràn ngữ cảnh. Tần suất này gợi ý nên kiểm tra hiện tượng một chunk thường xuyên được trả về cho câu không liên quan; tác động nhân quả của phép lấy trung bình vector passage chưa được kiểm chứng. Trong 15/15 câu tràn, chunk dài nhất trong top 5 là `tt_11_2020_điều_3_4_none_clause`, có 255736 ký tự. Các câu: O01, O02, O04, O06, O07, O08, O09, O12, O13, O14, O17, O19, O21, O22, O25. Embedding đã tách passage, nhưng lúc dựng prompt pipeline lấy lại toàn văn chunk. [scope_predictions.jsonl](../../output/diagnostics/scope_abc_4229c317/results/scope_predictions.jsonl)

Phân bố trạng thái hiệu lực của chunk đủ điều kiện: unknown 5439/5439. Khi nguồn mang nhãn unknown, hệ thống không thể suy ra văn bản còn hiệu lực. Số cảnh báo bằng 0 trên tập này chưa đo được khả năng phát hiện văn bản thật sự hết hiệu lực.

## Khi retrieval đúng, bao nhiêu câu còn căn cứ đúng Điều?

![Số câu dev có nguồn đúng và số câu còn căn cứ sau kiểm tra](figures/docx_full_9f23cb/grounding-dev.png)

![Kết quả kiểm tra tự động trên 81 câu có đúng Điều trong top 5](figures/docx_full_9f23cb/dev-hit-outcomes.png)

Bảng này đối chiếu thêm nguồn NLI đã giữ với các Điều trong gold. Với câu nhiều nguồn đúng, chỉ cần một Điều trùng để tính hit. Cột cuối dùng mẫu số là số câu đã hit@5.

Ví dụ dev: `gold_labor_code_2019_0001` có đúng văn bản và Điều trong top 5 nhưng không còn nhận định qua kiểm tra. [dev_citation_audit.jsonl](../../output/diagnostics/docx_full_9f23cb/dev/dev_citation_audit.jsonl)

| Tập | Hit@5 | Còn claim hỗ trợ | Còn claim hỗ trợ từ Điều gold | Trong các câu hit@5 |
|---|---|---|---|---|
| dev | 81/95 (85.3%, KTC 95% 76.8–91.0%) | 39/95 (41.1%, KTC 95% 31.7–51.1%) | 29/95 (30.5%, KTC 95% 22.2–40.4%) | 29/81 (35.8%, KTC 95% 26.2–46.7%) |

Test gốc từng được dùng ở lượt chạy lịch sử với index khác. Lượt DOCX dùng cấu hình đã khóa; lịch sử tiếp xúc khiến tập này không đáp ứng điều kiện của một tập giữ kín hoàn toàn. [config.json](../../output/generation/gen_qwen_prompt_20261204_065106_6573b0/test/config.json)

Trong bộ 50+50, 50 câu lao động có gold thuộc 1 văn bản. Điểm tách phạm vi của bộ này phụ thuộc vào cách đặt câu hỏi. [questions.json](../../output/retrieval/bge_docx_scope_ae1d0446/questions.json)

## Cấu hình và dấu vết tái lập

| Thành phần | Giá trị đã kiểm tra |
|---|---|
| Git trước lượt chạy | 8ddeb32e22f21723af5151a0b24a9c41cccc439b |
| Corpus DOCX · SHA-256 | 48c38adc9184fc453820553b69e12fb010c23733632f31e14356c46f275af4e6 |
| Dev viết lại · SHA-256 | 3422309f5c9a006c792b3558ee9cabb912e44a907fc93cae5f3062ec62b6c0da |
| Tệp gold gốc chứa split=test · SHA-256 | 858f2ccd8b5441a6a1cee3d2f6b4359492c97a65083994fb211e6b888b51ec90 |
| Index MiniLM / BGE-M3 · SHA-256 | e07fc8e67c1abdc8099ec4a9d9e2d364867e487d49d45d339257d9169c97e82e / 2519d7598ef3d3de7c9e53883af1bf554666c160845dca1e9407cf23c740d93f |
| Revision MiniLM / BGE-M3 | e8f8c211226b894fcb81acc59f3b34ba3efd5f42 / 5617a9f61b028005a4858fdac845db406aefb181 |
| Revision Qwen / NLI | a09a35458c702b33eeacc393d103063234e8bc28 / 8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c |
| Prompt · SHA-256 | 8a2c82e01b432de13a398182deece271c0a0690fb778c40af671e32400ae6048 |
| Generation | NF4 double quant, FP16, greedy, seed 42, batch 4, tối đa 512 token sinh |
| Ngữ cảnh | Top 5 theo điểm dense, point_only; input + 512 < 32.768 token |
| Kiểm tra | Đúng source và document_id; quote ≥6 từ; NLI max_length 512, ngưỡng 0,80 |

Các lượt đo mô hình mới dùng GPU Tesla T4 trên Colab. Tệp DOCX gốc, bản trích Word, checksum và các kết quả tải về được đối chiếu trong workspace. Các liên kết artifact tương đối mở từ bản sao dự án có thư mục output của lượt chạy.

## Độ phủ các Điều cần tìm

Với câu hỏi có nhiều căn cứ, Hit@5 chỉ yêu cầu một căn cứ xuất hiện. Bảng dưới đếm thêm số câu có đủ mọi cặp (văn bản, Điều) trong top 5 của BGE-M3. Mỗi cặp trùng trong cùng câu được đếm một lần.

| Tập | Câu nhiều cặp đúng | Cặp có trong corpus | Cặp xuất hiện @5 | Câu đủ mọi cặp @5 |
|---|---|---|---|---|
| Dev viết lại | 0 | 95/95 | 81/95 | 81/95 (85.3%, KTC 95% 76.8–91.0%) |
| Test gốc | 15 | 314/315 | 286/315 | 276/300 (92.0%, KTC 95% 88.4–94.6%) |

Căn cứ gold chưa có chunk đủ điều kiện trong index: gold_nd_145_2020_0340 → nd_145_2020, Điều 162. Câu hỏi vẫn nằm trong mẫu số cố định của test.

## Test gốc · Số liệu generation khôi phục từ log T4

![Ba bước kiểm tra trích dẫn trên 343 nhận định của test](figures/docx_full_9f23cb/citations-test.png)

Pipeline đã xử lý đủ 300/300 đầu vào và ghi 343 phần tử nhận định. Có 54/343 (15,7%) bị loại trước NLI. Trong 289 phần tử đến NLI, 223 được đánh dấu hỗ trợ, 66 chưa kết luận, 0 bị đánh dấu mâu thuẫn. Tỷ lệ ảo giác thực tế chưa được chấm độc lập. Log ghi 2 câu tràn ngữ cảnh. Các tỷ lệ bên dưới dùng mẫu số 343, kể cả phần tử sai cấu trúc. [colab_history.jsonl](../../output/diagnostics/docx_full_9f23cb/colab_history.jsonl)

| Kiểm tra trên test | Số nhận định | Tỷ lệ |
|---|---|---|
| Đúng mã văn bản của nguồn trong top 5 | 331/343 | 96.5% |
| Quote khớp nguyên văn | 289/343 | 84.3% |
| NLI hỗ trợ | 223/343 | 65.0% |
| NLI chưa kết luận | 66/343 | 19.2% |
| NLI mâu thuẫn | 0/343 | 0.0% |

Lỗi trước NLI: sai cấu trúc nhận định 7, mã nguồn ngoài top 5 1, sai mã văn bản 4, quote không khớp 42.

Colab ghi đã tạo `docx_full_9f23cb_test.zip` (98882 byte; SHA-256 phía T4 `5ff856c1d8ea651e0866c3712474fd1c6756706f85eab6a6cab22fe0e7626bd9`). Phiên T4 đã kết thúc trước khi tải ZIP test về máy. Chỉ các số liệu xuất hiện trong lịch sử CLI được báo cáo. Tỷ lệ từ chối, JSON lỗi, số câu còn căn cứ, mức hỗ trợ đúng Điều theo câu, thời gian và VRAM của test: TBD. Hai bộ đếm theo nhận định và theo câu dùng mẫu số khác nhau.

## Phép đo cần bổ sung để xác định nguyên nhân

![Quy trình chấm độc lập qua hai vòng](figures/docx_full_9f23cb/dev-rating-protocol.png)

Trên dev, hai người chấm độc lập đọc câu hỏi và top 5 trước khi xem đầu ra Qwen. Với mỗi câu, đánh dấu nguồn đủ, đủ một phần hoặc thiếu; ghi chính xác chunk chứa chủ thể, điều kiện, ngoại lệ và mức tiền nếu liên quan. Sau đó đối chiếu toàn bộ câu trả lời với đáp án tham chiếu đã thẩm định, chấp nhận nguồn hợp lệ ngoài Điều gold, chấm đúng/đủ và kiểm tra cả nhận định NLI giữ lẫn loại. Báo độ đồng thuận và tỷ lệ Qwen trả lời đúng trong từng nhóm đủ/thiếu nguồn. Các phép đo này hiện là TBD.

Để kiểm tra khả năng khái quát, cần tập câu hỏi độc lập trên nhiều văn bản, ngưỡng được khóa trước và đầu ra theo câu được lưu bền vững. Để kiểm tra riêng tác động của số Điều, dùng cặp câu giữ nguyên ý nghĩa, chỉ đổi phần gợi ý, rồi so BM25 và dense trên cùng các cặp.

## Trạng thái và giới hạn

Các chỉ số test theo câu cần tệp dự đoán và audit gốc. Lượt test đã được giữ đúng một lần theo cấu hình khóa.

Đối chiếu thủ công hai người chấm, độ đầy đủ từng câu trả lời và độ đồng thuận: TBD. Những câu có số Điều trong test và câu dev đã viết lại cần được diễn giải riêng. Hệ thống không thay thế tư vấn pháp lý.

Cấu hình khóa, revision, checksum đầu vào và tham số sinh: [lock.json](../../output/diagnostics/docx_full_9f23cb/lock.json).
