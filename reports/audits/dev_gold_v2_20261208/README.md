# Gold dev theo DOCX và kết quả truy xuất

95 câu dev. Mỗi ô là số câu trúng / 95. Một câu trúng khi có ít nhất một căn cứ được chấp nhận trong top k. Đơn vị thông thường là văn bản và Điều. Riêng bốn câu địa bàn cần đúng chunk chứa dòng huyện/xã đã đối chiếu trong Phụ lục. Chỉ số này không đo câu trả lời đủ ý hay hiệu lực pháp lý.

| Retriever | Bộ chấm | Hit@1 | Hit@3 | Hit@5 | Hit@10 |
|---|---|---:|---:|---:|---:|
| BM25 | Gold cũ · câu cũ | 46 | 62 | 71 | 83 |
| BM25 | Gold mới · câu cũ | 50 | 65 | 73 | 83 |
| BM25 | Gold mới · 9 câu đã làm rõ | 52 | 67 | 74 | 83 |
| MiniLM | Gold cũ · câu cũ | 29 | 50 | 57 | 69 |
| MiniLM | Gold mới · câu cũ | 33 | 54 | 59 | 70 |
| MiniLM | Gold mới · 9 câu đã làm rõ | 36 | 55 | 61 | 72 |
| BGE-M3 | Gold cũ · câu cũ | 57 | 72 | 81 | 89 |
| BGE-M3 | Gold mới · câu cũ | 62 | 78 | 87 | 92 |
| BGE-M3 | Gold mới · 9 câu đã làm rõ | 64 | 82 | 90 | 94 |
| BM25 + BGE-M3 (RRF) | Gold cũ · câu cũ | 54 | 71 | 82 | 89 |
| BM25 + BGE-M3 (RRF) | Gold mới · câu cũ | 60 | 75 | 84 | 90 |
| BM25 + BGE-M3 (RRF) | Gold mới · 9 câu đã làm rõ | 62 | 80 | 86 | 90 |

![Hit theo k](hit-at-k.png)

![Chuyển trạng thái ở k bằng 5](changed-hits.png)

## Đối chiếu từng thay đổi

Chỉ thêm văn bản/Điều trực tiếp trả lời cùng câu hỏi với cùng chủ thể, điều kiện và hệ quả. D003 và D017 nhận Điều đầy đủ vì hai Khoản của cùng Điều bao quát hai trường hợp. Đối với D087, Thông tư dẫn sang Nghị định chứa định nghĩa. D091–D094 dùng Điều 3 làm căn cứ ban hành danh mục và kiểm tra đúng dòng Phụ lục, kể cả khi metadata chunk mang nhãn Điều 5.

| Mã | Điều chỉnh | Gold cũ | Gold mới |
|---|---|---|---|
| D003 | Thêm căn cứ tương đương | labor_code_2019 Đ.5 K.1 | labor_code_2019 Đ.5 K.1, labor_code_2019 Đ.170 |
| D006 | Thêm căn cứ tương đương | labor_code_2019 Đ.52 K.1 | labor_code_2019 Đ.52 K.1, nd_145_2020 Đ.14 |
| D007 | Thêm căn cứ tương đương | labor_code_2019 Đ.47 K.3 | labor_code_2019 Đ.47 K.3, nd_145_2020 Đ.8 K.5 |
| D010 | Thêm căn cứ tương đương | labor_code_2019 Đ.21 K.1 | labor_code_2019 Đ.21 K.1, tt_10_2020 Đ.3 K.5 |
| D017 | Thêm căn cứ tương đương | labor_code_2019 Đ.98 K.1 | labor_code_2019 Đ.98 K.1, nd_145_2020 Đ.55 |
| D021 | Thêm căn cứ tương đương | labor_code_2019 Đ.46 K.2 | labor_code_2019 Đ.46 K.2, nd_145_2020 Đ.8 K.3 |
| D023 | Thêm căn cứ tương đương | labor_code_2019 Đ.118 K.2 | labor_code_2019 Đ.118 K.2, nd_145_2020 Đ.69 K.2 |
| D024 | Thêm căn cứ tương đương | labor_code_2019 Đ.145 K.1 | labor_code_2019 Đ.145 K.1, tt_09_2020 Đ.3 K.2 |
| D025 | Thêm căn cứ tương đương | labor_code_2019 Đ.5 K.1 | labor_code_2019 Đ.5 K.1, labor_code_2019 Đ.35 K.1 |
| D028 | Làm rõ phạm vi | labor_code_2019 Đ.174 K.1 | labor_code_2019 Đ.174 K.1 |
| D039 | Làm rõ phạm vi | labor_code_2019 Đ.181 K.1 | labor_code_2019 Đ.181 K.1 |
| D051 | Thêm căn cứ tương đương | labor_code_2019 Đ.21 K.1 | labor_code_2019 Đ.21 K.1, tt_10_2020 Đ.3 |
| D052 | Làm rõ phạm vi | labor_code_2019 Đ.74 K.3 | labor_code_2019 Đ.74 K.3 |
| D060 | Thêm căn cứ tương đương | labor_code_2019 Đ.107 K.4 | labor_code_2019 Đ.107 K.4, nd_145_2020 Đ.62 K.1 |
| D064 | Sửa vị trí | nd_12_2022 Đ.30 K.2 | nd_12_2022 Đ.30 K.3 a |
| D065 | Làm rõ phạm vi | nd_12_2022 Đ.7 K.8 | nd_12_2022 Đ.7 K.8 |
| D066 | Làm rõ phạm vi | nd_12_2022 Đ.43 K.8 | nd_12_2022 Đ.43 K.8 |
| D067 | Thêm căn cứ tương đương | nd_12_2022 Đ.41 K.7 | nd_12_2022 Đ.41 K.7, nd_12_2022 Đ.4 K.46 |
| D075 | Làm rõ phạm vi | nd_283_2026 Đ.17 K.1 | nd_283_2026 Đ.17 K.1 |
| D076 | Làm rõ phạm vi | nd_283_2026 Đ.61 K.3 | nd_283_2026 Đ.61 K.3 |
| D079 | Làm rõ phạm vi | nd_283_2026 Đ.53 K.3 | nd_283_2026 Đ.53 K.3 |
| D086 | Làm rõ phạm vi | tt_08_2026 Đ.13 K.1 | tt_08_2026 Đ.13 K.1 |
| D087 | Sửa vị trí | tt_08_2026 Đ.3 K.2 | nd_337_2025 Đ.3 K.4 |
| D091 | Sửa vị trí | tt_19_2021 Đ.5 K.3 | tt_19_2021 Đ.3 · tt_19_2021_điều_5_3_none_clause__occ4 |
| D092 | Sửa vị trí | tt_19_2021 Đ.5 K.7 | tt_19_2021 Đ.3 · tt_19_2021_điều_5_7_none_clause__occ3 |
| D093 | Sửa vị trí | tt_19_2021 Đ.5 K.1 | tt_19_2021 Đ.3 · tt_19_2021_điều_5_1_none_clause__occ25 |
| D094 | Sửa vị trí | tt_19_2021 Đ.5 K.3 | tt_19_2021 Đ.3 · tt_19_2021_điều_5_3_none_clause__occ10 |

## Chín câu làm rõ phạm vi

- **D028**. Cũ: Điều lệ của tổ chức đại diện người lao động tại cơ sở phải quy định những nội dung gì về phí thành viên và quản lý tài chính? Mới: Điều lệ của tổ chức của người lao động tại doanh nghiệp phải quy định những gì về phí thành viên và quản lý tài chính?
- **D039**. Cũ: Cơ quan quản lý lao động phải phối hợp với những tổ chức nào để hỗ trợ các bên đối thoại và thương lượng tập thể? Mới: Khi hỗ trợ hai bên giải quyết tranh chấp lao động, cơ quan quản lý nhà nước về lao động phải phối hợp với những tổ chức nào?
- **D052**. Cũ: Trong thương lượng tập thể có nhiều doanh nghiệp tham gia, Hội đồng thương lượng tập thể có trách nhiệm hỗ trợ các bên đạt thỏa thuận như thế nào? Mới: Trong thương lượng tập thể, Ủy ban nhân dân cấp tỉnh hỗ trợ các bên đạt thỏa thuận khi nào? Nếu các bên chưa yêu cầu thì cần điều kiện gì?
- **D065**. Cũ: Doanh nghiệp dịch vụ việc làm đã thu tiền trái quy định phải khắc phục hậu quả đối với khoản tiền đã thu như thế nào? Mới: Doanh nghiệp hoạt động dịch vụ việc làm khi giấy phép đã hết hạn phải xử lý khoản tiền đã thu của người sử dụng dịch vụ và tiền lãi như thế nào theo Nghị định 12/2022/NĐ-CP?
- **D066**. Cũ: Nghị định 12/2022/NĐ-CP quy định xử phạt hành chính thế nào với hành vi lừa người lao động Việt Nam ở lại nước ngoài trái phép khi chưa đến mức truy cứu hình sự? Mới: Theo Nghị định 12/2022/NĐ-CP, mức phạt tiền đối với doanh nghiệp trúng thầu công trình ở nước ngoài lừa người lao động Việt Nam ở lại nước ngoài trái phép là bao nhiêu, nếu hành vi chưa đến mức truy cứu trách nhiệm hình sự?
- **D075**. Cũ: Doanh nghiệp tạm chuyển người lao động sang công việc khác với hợp đồng không đúng quy định thì bị phạt thế nào theo Nghị định 283/2026/NĐ-CP? Mới: Theo Nghị định 283/2026/NĐ-CP, doanh nghiệp tạm chuyển người lao động sang công việc khác mà không báo trước ba ngày làm việc thì hành vi này thuộc khung phạt tiền nào trước khi áp dụng quy tắc về mức phạt cho tổ chức?
- **D076**. Cũ: Trưởng đoàn kiểm tra do Bộ trưởng thành lập có thẩm quyền phạt cảnh cáo trong lĩnh vực lao động và bảo hiểm xã hội theo Nghị định 283/2026/NĐ-CP không? Mới: Trưởng đoàn kiểm tra do Bộ trưởng Bộ Nội vụ thành lập có quyền phạt cảnh cáo trong lĩnh vực lao động theo Nghị định 283/2026/NĐ-CP không?
- **D079**. Cũ: Theo Nghị định 283/2026/NĐ-CP, hành vi ép hoặc dụ người lao động Việt Nam ở lại nước ngoài trái phép bị xử phạt hành chính ra sao khi không bị truy cứu hình sự? Mới: Theo Nghị định 283/2026/NĐ-CP, một cá nhân bên ngoài doanh nghiệp, không thuộc các nhóm đơn vị đưa lao động đi làm việc hay đào tạo ở nước ngoài, dụ người lao động Việt Nam ở lại nước ngoài trái phép thì thuộc khung phạt tiền nào nếu không bị truy cứu trách nhiệm hình sự?
- **D086**. Cũ: Hệ thống thông tin và cơ sở dữ liệu phục vụ hợp đồng lao động điện tử phải tuân theo khung kiến trúc và các tiêu chuẩn kỹ thuật nào? Mới: Khi kết nối hệ thống thông tin hoặc cơ sở dữ liệu khác của cơ quan nhà nước với Nền tảng hợp đồng lao động điện tử, hệ thống phải tuân theo khung kiến trúc và các tiêu chuẩn kỹ thuật nào?

## Kiểm tra lại

Cùng 5.439 chunk DOCX và cùng index. Dùng bảng xếp hạng đã lưu cho 86 câu giữ nguyên. Mã hóa chín câu sửa trên Tesla T4 rồi xếp hạng lại cả bốn nhánh. BM25 dùng underthesea, RRF dùng 50 ứng viên mỗi nhánh và hằng số 60. Đã tái hiện toàn bộ 16 ô của bảng cũ. Nhánh giữa chỉ thay nhãn trên cùng thứ hạng, giúp tách ảnh hưởng của việc viết lại câu hỏi. Test gốc không tham gia.

[Số đếm theo Điều và Khoản, cấu hình và SHA-256](metrics.json) · [Top 10 và hạng trúng từng câu](per_query.json) · [Đoạn DOCX đối chiếu từng mã](../dev_gold_docx_20261208/evidence.json).

Các kết quả đánh giá khả năng tìm căn cứ trong corpus. Hệ thống không thay thế tư vấn pháp lý.
