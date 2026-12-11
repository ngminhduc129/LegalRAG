from pathlib import Path
import json
out=Path(__file__).parent
old=Path('output/ocr_legal_labels_1795795082025')
def misses(root):
    rows=map(json.loads,(root/'after/differences.jsonl').read_text(encoding='utf-8').splitlines())
    return [r for r in rows if r['level']=='Mục' and r['side']=='word']
def key(r):return (r['document'],*r['location'])
remaining=set(map(key,misses(out)))
# PDF page and baseline OCR line located from the heading and following article.
locations=[(3,14),(5,5),(16,32),(28,4),(31,25),(72,14),(80,11),(81,21),(4,4),(6,9),(18,2),(33,18),(37,4),(54,7),(55,5),(59,2),(61,10),(66,22),(77,4),(5,23),(8,3),(14,37),(17,18)]
notes=['Mất nhãn Mục và sai số Chương II thành JI','Đọc đúng Mục 2 nhưng mất Chương II','Mất chữ Mục, PSM 3 vẫn đọc ca Me 3','Nhãn Mục biến thành nhiễu và có tiền tố trước Chương IV','Số 2 thành dấu hỏi','Số 1 dính vào nhãn, lượt đọc lại ra Mục l1','Số dính chữ. Sau phục hồi đúng Mục 2, dẫn chiếu Chương II ở trang 78–79 làm bộ chấm đổi chương cha','Sai chữ và dính số. Sau phục hồi đúng Mục 3, dẫn chiếu Chương II ở trang 78–79 làm bộ chấm đổi chương cha','Mất số và phần lớn chữ Mục','Dấu gạch thay toàn bộ nhãn','Dính số và nhiễu trước nhãn','Mất nhãn, chỉ còn HP','Dấu ngoặc giữa chữ và số','Nhiễu giữa chữ và số, Chương IX cũng hỏng','Mất dòng nhãn; lượt đọc lại vẫn ra dấu hỏi','Đọc đúng Mục 3, mất Chương IX ở trang 54','Nhiễu trước và sau nhãn, mất Chương IX','Dính số và sai chữ','DOCX part1 ¶1022 và part2 ¶55 cùng ghi XI/2; PDF có nhãn trang 72 trước Điều 98, trang 77 sang Điều 102 không lặp nhãn','Sai chữ và dính số','Số thành dấu hỏi','Dính số','Dính số và nhiễu trước nhãn']
rows=misses(old)
assert len(rows)==len(locations)==len(notes)==23
parts=['# Đối chiếu 23 Mục chưa khớp của lần đo trước','', 'Trang là số trang vật lý trong PDF (bắt đầu từ 1). Với nhãn bị mất, dòng trích là vị trí tiêu đề hoặc Điều kế tiếp. Mốc lặp ở DOCX được giữ trong mẫu số.','', '| Văn bản | Chương/Mục | Vị trí DOCX | Trang PDF · dòng OCR cũ | OCR cũ | Nguyên nhân | Sau sửa |','|---|---|---|---|---|---|---|']
for r,(p,i),note in zip(rows,locations,notes,strict=True):
    doc=r['document'];seq=json.loads((old/'pages'/doc/f'page-{p:03}.json').read_text(encoding='utf-8'))['text'].splitlines()
    snippet=seq[i-1].replace('|','\\|')
    part,para,_=r['location']
    status='Còn lệch' if key(r) in remaining else 'Khớp'
    parts.append(f"| {doc} | {'/'.join(r['path']).upper()} | {part} ¶{para} | {p} · {i} | {snippet} | {note} | {status} |")
(out/'doi_chieu_23_muc.md').write_text('\n'.join(parts)+'\n',encoding='utf-8')
