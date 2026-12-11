from pathlib import Path
import json,html
from collections import Counter
root=Path(__file__).resolve().parent
a=root/'audit';m=json.loads((a/'metrics.json').read_text(encoding='utf-8'));rows=m['by_document'];t=m['total']
verified=[
 ('145/2020/NĐ-CP','Khoản 1 Điều 89','Dẫn chiếu “Điều 162” đứng đầu dòng trong một câu. PDF sinh nhầm chunk Điều 162.','nd145_p62.png'),
 ('10/2024/NĐ-CP','Khoản 1 Điều 1','PDF gốc ghi “1.”. Chunk PDF chứa “„ 1.” và gộp nội dung vào phần mở đầu Điều 1.','nd10_p2.png'),
 ('12/2022/NĐ-CP','Điểm c Khoản 1 Điều 13','PDF gốc ghi “c)”. Đầu ra OCR có “©)” và nội dung điểm c nối vào cuối điểm b.','nd12_p17.png'),
 ('12/2022/NĐ-CP','Điểm e Khoản 3 Điều 6','Cả trang PDF gốc và DOCX ghi “tổ chức phát hành”; chunk PDF ghi “tô chức phát hành”.','nd12_p9.png')]
stats=[]
for ocr in [True,False]:
 rs=[r for r in rows if bool(r['ocr_pages'])==ocr]
 stats.append(dict(group='Có dùng OCR' if ocr else 'Chỉ lớp chữ',documents=len(rs),pairs=sum(r['paired'] for r in rs),matches=sum(r['exact'] for r in rs),accent=sum(r['accent_or_d'] for r in rs)))
c=max(map(json.loads,(root/'tt_11_2020/word.jsonl').read_text(encoding='utf-8').splitlines()),key=lambda c:len(c['content']))
extra=dict(groups=stats,verified=verified,word_outlier=dict(chunk=c['chunk_id'],characters=len(c['content']),start=c['word_start'],end=c['word_end']))
(a/'verified.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2),encoding='utf-8')
def table(headers,body):
 return '<table><thead><tr>'+''.join('<th>'+html.escape(str(h))+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in line)+'</tr>' for line in body)+'</tbody></table>'
content=['<!doctype html><html lang="vi"><meta charset="utf-8"><title>Đối chiếu chunk pháp luật</title><style>body{max-width:1150px;margin:40px auto;font:16px/1.5 system-ui;color:#19252b;padding:0 20px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:6px;border-bottom:1px solid #ccc;text-align:right}th:first-child,td:first-child{text-align:left}th{background:#eff4f4}a{color:#075761}</style><h1>Đối chiếu chunk Word và PDF</h1>']
content+=['<p>Chuẩn so sánh là nội dung và cấu trúc pipeline đọc được từ Word. Hai phần Công báo của NĐ 145/2020 và TT 11/2020 được nối trước khi parse. Bốn DOCX khóa chỉnh sửa dùng bố cục Word sẵn có. Bản PDF dùng run ocr_rerun_20261115, Tesseract 300 DPI, PSM 6 trên trang cần OCR. Hash của từng PDF khớp manifest. Hai phiên bản Git dùng cùng mã parser và chunker.</p>',table(['Nhóm PDF','Văn bản','Cặp duy nhất','Nội dung khớp','Lượt khác dấu hoặc đ/d'],[x.values() for x in stats]),'<h2>Chi tiết theo văn bản</h2>',table(['Văn bản','Chunk Word','Chunk PDF','Trang dùng OCR','Cặp duy nhất','Nội dung khác','Thiếu Điều','Thiếu Khoản','Thiếu Điểm','Thừa Điều','Thừa Khoản','Thừa Điểm','Lượt khác dấu hoặc đ/d'],[[r[k] for k in ['number','word','pdf','ocr_pages','paired','different','pdf_missing_article','pdf_missing_clause','pdf_missing_point','pdf_extra_article','pdf_extra_clause','pdf_extra_point','accent_or_d']] for r in rows])]
content+=['<p>Thiếu/thừa tính theo địa chỉ phân cấp so với Word trong cùng văn bản và vai trò cấu trúc. Một Điều lệch có thể kéo theo nhiều Khoản và Điểm. Sai khác văn bản được đo trên các cặp ghép duy nhất cùng địa chỉ Điều/Khoản/Điểm, sau chuẩn hóa NFC và khoảng trắng. Trường content được so riêng với tiêu đề. So chữ bỏ số và dấu câu khi dò các cặp từ thay thế đơn lẻ. Số lượt khác dấu là chỉ báo để kiểm tra. Các khóa trùng, phụ lục và phần mở đầu không tham gia mẫu tính chính tả.</p>','<h2>Đã kiểm tra trên ảnh PDF gốc</h2><ul>']
for n,k,desc,img in verified:content.append(f'<li><b>{n}, {k}</b>. {desc} <a href="../{img}">Trang gốc</a></li>')
content+=['</ul><h2>Ngoại lệ TT 11/2020</h2>',f'<p>Pipeline Word gộp bảng danh mục vào chunk Khoản 4 Điều 3 dài {len(c["content"]):,} ký tự, từ phần 1 trang 4 đến phần 2 trang 64. Đầu ra Word có 0 chunk phụ lục, PDF có 159. Văn bản này cần kiểm tra ranh giới phụ lục trước khi dùng Word làm chuẩn.</p>','<p><a href="structural.jsonl">Địa chỉ và vị trí nghi tách sai</a> · <a href="spelling_candidates.jsonl">Từng cặp từ và ngữ cảnh</a> · <a href="text.jsonl">Nội dung và tiêu đề khác nhau</a> · <a href="nonbody.jsonl">Đối chiếu ngoài thân điều</a> · <a href="metrics.json">Metrics</a></p></html>']
(a/'report.html').write_text(''.join(content),encoding='utf-8')
print(stats)

