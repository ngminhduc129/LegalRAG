from pathlib import Path
import json,re,hashlib,unicodedata
w=Path(__file__).resolve().parent
read=lambda p:json.loads(Path(p).read_text(encoding='utf8'))
lines=lambda p:list(map(json.loads,Path(p).read_text(encoding='utf8').splitlines()))
old=lines('data/qa/dev_no_article_numbers_20261203.jsonl')
audit=read('reports/audits/dev_gold_docx_20261208/evidence.json')
chunks=lines('data/chunks/docx_legal_v1/all_legal_aware.jsonl')
questions={
28:'Điều lệ của tổ chức của người lao động tại doanh nghiệp phải quy định những gì về phí thành viên và quản lý tài chính?',
39:'Khi hỗ trợ hai bên giải quyết tranh chấp lao động, cơ quan quản lý nhà nước về lao động phải phối hợp với những tổ chức nào?',
52:'Trong thương lượng tập thể, Ủy ban nhân dân cấp tỉnh hỗ trợ các bên đạt thỏa thuận khi nào? Nếu các bên chưa yêu cầu thì cần điều kiện gì?',
65:'Doanh nghiệp hoạt động dịch vụ việc làm khi giấy phép đã hết hạn phải xử lý khoản tiền đã thu của người sử dụng dịch vụ và tiền lãi như thế nào theo Nghị định 12/2022/NĐ-CP?',
66:'Theo Nghị định 12/2022/NĐ-CP, mức phạt tiền đối với doanh nghiệp trúng thầu công trình ở nước ngoài lừa người lao động Việt Nam ở lại nước ngoài trái phép là bao nhiêu, nếu hành vi chưa đến mức truy cứu trách nhiệm hình sự?',
75:'Theo Nghị định 283/2026/NĐ-CP, doanh nghiệp tạm chuyển người lao động sang công việc khác mà không báo trước ba ngày làm việc thì hành vi này thuộc khung phạt tiền nào trước khi áp dụng quy tắc về mức phạt cho tổ chức?',
76:'Trưởng đoàn kiểm tra do Bộ trưởng Bộ Nội vụ thành lập có quyền phạt cảnh cáo trong lĩnh vực lao động theo Nghị định 283/2026/NĐ-CP không?',
79:'Theo Nghị định 283/2026/NĐ-CP, một cá nhân bên ngoài doanh nghiệp, không thuộc các nhóm đơn vị đưa lao động đi làm việc hay đào tạo ở nước ngoài, dụ người lao động Việt Nam ở lại nước ngoài trái phép thì thuộc khung phạt tiền nào nếu không bị truy cứu trách nhiệm hình sự?',
86:'Khi kết nối hệ thống thông tin hoặc cơ sở dữ liệu khác của cơ quan nhà nước với Nền tảng hợp đồng lao động điện tử, hệ thống phải tuân theo khung kiến trúc và các tiêu chuẩn kỹ thuật nào?'}
# Only independently sufficient passages qualify. Articles 170 and 55 cover both branches when read in full.
accept={3:[1],6:[0],7:[0],10:[0],17:[0],21:[0],23:[0],24:[0],25:[0],51:[0],60:[0],67:[0]}
new=[]
for i,(q,r) in enumerate(zip(old,audit,strict=True),1):
 assert q['id']==r['id'] and q['question']==r['question']
 g=dict(q['relevant'][0]);refs=[g];n=dict(q,question=questions.get(i,q['question']),relevant=refs)
 n.pop('notes',None)
 if i==64:g.update(clause='3',point='a')
 if i==87:
  g.update(document_id='nd_337_2025',article='3',clause='4')
  n['source_cross_reference']={'document_id':'tt_08_2026','article':'3','clause':'7','role':'Dẫn chiếu đến định nghĩa, không tự nêu định nghĩa.'}
 if i>=91 and i<=94:
  ev=r['gold_evidence'][-1];surname=r['gold_evidence'][-2]
  def norm(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
  cids=[c['chunk_id'] for c in chunks if c.get('retrieval_eligible',True) and c['source_file']==ev['file'] and c['paragraph_start']<=surname['paragraph']<=ev['paragraph']<=c['paragraph_end'] and norm(ev['quote']) in norm(c['content'])]
  assert len(cids)==1,(i,cids)
  refs[:]=[dict(document_id=g['document_id'],article='3',evidence_chunk_ids=cids)]
  n['appendix_locator']=dict(district=surname['quote'],paragraphs=[surname['paragraph'],ev['paragraph']],file=ev['file'],source_sha256=ev['sha256'])
 for j in accept.get(i,[]):
  ev=r['additional_evidence'][j];a=re.search(r'Điều (\d+)',ev['locator'])[1];cl=re.search(r'khoản (\d+)',ev['locator'],re.I)
  ref={'document_id':ev['doc'],'article':a}
  if cl and i not in (3,17):ref['clause']=cl[1]
  refs.append(ref)
 n['audit_code']=r['code'];new.append(n)
file=Path('data/qa/dev_docx_v2_20261208.jsonl')
file.write_text(''.join(json.dumps(q,ensure_ascii=False)+'\n' for q in new),encoding='utf8')
(w/'queries.json').write_text(json.dumps(questions,ensure_ascii=False),encoding='utf8')
print(hashlib.sha256(file.read_bytes()).hexdigest())


