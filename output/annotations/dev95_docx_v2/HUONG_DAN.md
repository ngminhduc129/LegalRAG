# Chấm độc lập top 5 và câu trả lời trên 95 câu dev

## Phát và thu phiếu

1. Điều phối giữ bộ đầy đủ. Chỉ gửi tệp HTML trong `01_phat_truoc` mang đúng tên người A hoặc B. Mở bằng Edge hoặc Chrome trên máy tính. Hai người làm độc lập; thứ tự câu khác nhau, mã D001–D095 dùng chung. Có thể lưu nháp JSON và khôi phục ở máy khác. Nên tải nháp cuối mỗi buổi.
2. Mỗi người đọc đúng 5 nguồn theo thứ hạng S1–S5. Ghi ý câu hỏi yêu cầu, nhãn **Đủ / Một phần / Thiếu**, mã nguồn và cụm từ làm căn cứ. Phải xét chủ thể, điều kiện, ngoại lệ, thời hạn, số tiền và đơn vị khi liên quan. Đúng tên Điều chưa đủ để gán **Đủ**. Chấp nhận nhiều nguồn bổ sung nhau. Không suy diễn từ kiến thức ngoài top 5 ở vòng này.
3. Thu cả hai tệp JSON **đã chốt** vòng 1 và giữ bản gốc. Sau đó mới phát riêng hai phiếu trong `02_dieu_phoi_giu`. Người chấm nhập lại JSON vòng 1 của chính mình. Không gửi manifest hoặc phiếu của người kia trước khi hoàn tất.
4. Vòng 2 hiển thị đoạn Word có định vị, chọn theo Điều gold. Đoạn này là gợi ý tra cứu. Với mỗi câu, ghi đáp án đối chiếu theo từng ý và nguồn, rồi chốt trước khi xem Qwen. Nếu phạm vi trích chưa đủ, tra bản DOCX theo tên tệp trong `data/raw/docx` và ghi số đoạn, Điều/Khoản/Điểm. Chấp nhận căn cứ pháp lý tương đương ngoài Điều gold. Không xác minh được thì ghi rõ và chọn **Chưa thể xác định** cho tiêu chí tương ứng.
5. Chấm riêng nội dung **Qwen sinh** và **câu cuối sau lọc**. Đọc cả đầu ra thô nếu Qwen sinh JSON lỗi. Chỉ chấm phần văn bản có thể hiểu được; ghi lỗi định dạng riêng trong giải thích. Với mỗi đầu ra, chấm **độ đúng** và **độ đủ** độc lập. Đúng nhưng bỏ một ngoại lệ có thể làm đổi kết luận thì phải ghi ý sai hoặc phạm vi sai. Một câu từ chối được ghi **Không có trả lời nội dung** và **Thiếu toàn bộ** nếu không đưa ra ý trả lời; ghi rõ từ chối có hợp lý với nguồn mà mô hình nhận hay không.
6. Thu thêm hai JSON vòng 2 đã chốt. Điều phối dùng Python 3.10 trở lên, chạy trong thư mục bộ chấm. Thay các tên minh họa bằng bốn tệp thực tế (thứ tự bất kỳ).

```bash
python combine.py manifest.json A1.json B1.json A2.json B2.json --output doi_chieu.json
```

Tệp đối chiếu giữ nguyên hai bộ nhãn, tỷ lệ đồng thuận và Cohen’s κ không trọng số riêng cho từng tiêu chí trước phân xử. κ là null nếu cả hai luôn chọn cùng một hạng duy nhất. Với mỗi câu có bất đồng, đối chiếu lý do và nguồn Word, ghi kết luận vào `adjudicated` và `adjudication_note` trên một bản sao. Kể cả khi trùng nhãn, điều phối cần rà soát các trường hợp hai người dùng đáp án đối chiếu khác nhau hoặc chọn chưa xác định. Chỉ tổng hợp tỷ lệ theo nguyên nhân sau khi phân xử; công bố tử số, mẫu số, số chưa xác định và số lỗi nhiều khâu. Không tính phiếu chưa chấm là kết quả.

## Quy ước đọc nhãn

**Độ đúng** — *Đúng* khi mọi nhận định trả lời đều chính xác theo nguồn đối chiếu; *Có ý sai* khi có cả ý đúng và sai; *Sai toàn bộ* khi không có ý trả lời nào đúng. **Độ đủ** — *Đủ ý* khi trả lời hết các ý bắt buộc và điều kiện quyết định; *Một phần* khi còn thiếu ít nhất một ý; *Thiếu toàn bộ* khi chưa trả lời được ý nào.

| Khâu | Bằng chứng để gán |
|---|---|
| Retrieval | Chỉ ra chunk phù hợp có trong index nhưng ngoài top 5; ghi chunk_id hoặc định vị đủ để điều phối tìm lại. |
| Chunking | Đối chiếu DOCX cho thấy phần dẫn, điều kiện, nội dung hoặc nhãn phân cấp bị cắt, gắn nhầm hay ghép sai. Ghi đoạn Word và chunk bị ảnh hưởng. |
| Qwen | Top 5 có đủ căn cứ cho ý đang xét nhưng Qwen bỏ sót, chọn nhầm nguồn, diễn giải sai, từ chối không phù hợp hoặc sinh sai định dạng. |
| Bộ lọc sau Qwen | Ý đúng trong đầu ra thô bị bỏ, hoặc ý sai được giữ trong câu cuối. Ghi cụ thể ý và nguồn. |
| Nhiều khâu | Có chứng cứ cho từng lỗi nối tiếp nhau. Liệt kê các khâu trong phần giải thích. |
| Chưa đủ bằng chứng | Chỉ biết top 5 thiếu hoặc kết quả sai nhưng chưa tìm được nguyên nhân; gồm cả dữ kiện chưa có trong corpus. |
| Không thấy lỗi | Đầu ra phù hợp với câu hỏi và bằng chứng; có thể gồm từ chối hợp lý. Ghi rõ nếu nguồn vẫn thiếu. |

Để tính khả năng trả lời của Qwen khi nguồn đủ, lấy số câu **vòng 1 Đủ, Qwen Đúng và Đủ ý** chia cho tổng số câu **vòng 1 Đủ** sau phân xử. Tính riêng cùng tỷ lệ cho câu cuối sau lọc. Báo riêng từ chối đúng trên nhóm thiếu, lỗi nguồn và trường hợp chưa phân định được. Độ đúng theo nội dung văn bản không xác nhận hiệu lực pháp lý hiện tại.
