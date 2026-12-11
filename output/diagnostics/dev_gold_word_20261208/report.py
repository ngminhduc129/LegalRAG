from pathlib import Path
import json,hashlib,os,urllib.parse,re
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
dest=Path('reports/audits/dev_gold_docx_20261208')
data=json.loads((dest/'evidence.json').read_text(encoding='utf8'))
status=Counter(r['status'] for r in data);roles=Counter(r['additional_role'] for r in data)
assert sum(status.values())==sum(roles.values())==95
def draw(counts,title,labels,colors,name):
    fig,ax=plt.subplots(figsize=(9,3.9));fig.subplots_adjust(left=.38,right=.94,top=.79,bottom=.17)
    fig.text(.04,.93,title,fontsize=17,weight='bold',color='#153f45')
    fig.text(.04,.845,'95 câu dev viết lại  ·  Mỗi câu được tính một lần trong hình',fontsize=10,color='#47656a')
    vals=list(counts.values());ax.barh(labels,vals,color=colors,height=.58)
    for i,v in enumerate(vals):ax.text(v+.9,i,f'{v}/95',va='center',fontsize=11)
    ax.invert_yaxis();ax.set_xlim(0,max(vals)*1.16);ax.set_xlabel('Số câu');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
    for sp in ax.spines.values():sp.set_visible(False)
    ax.tick_params(length=0);fig.savefig(dest/name,dpi=180,bbox_inches='tight',pad_inches=.27);plt.close(fig)
order=['Nhãn phù hợp','Lệch phạm vi/chủ thể','Nhầm Phụ lục với Điều','Nhãn chỉ bao phủ một trường hợp','Sai Khoản']
draw({k:status[k] for k in order},'Đối chiếu nhãn Điều/Khoản với DOCX',order,['#17746a','#c77935','#9a4756','#9c8542','#855875'],'gold-docx.png')
rs=['Chưa ghi nhận thêm','Bổ trợ hoặc chỉ áp dụng có điều kiện','Căn cứ song song/trực tiếp','Thay thế cho chủ thể/thuật ngữ đã sửa']
draw({k:roles[k] for k in rs},'Căn cứ tìm thêm khi đọc các văn bản',['Chưa ghi nhận căn cứ khác','Bổ trợ / có điều kiện','Song song / trực tiếp','Sửa căn cứ theo câu hỏi'],['#8499a0','#557da4','#167668','#a05e3f'],'additional.png')
def link(p):
 return urllib.parse.quote(os.path.relpath(p,dest).replace(os.sep,'/'),safe='/.-_')
def fmt(e):
 f=e['file'];return f"[{e['doc']}]({link(Path('data/raw/docx')/f)}) · {e['locator']} · ¶{e['paragraph']} (tr. {e['page']})"
def refs(es):return '<br>'.join(fmt(e) for e in es) or '—'
def initial(r):
 g=r['original_gold'];return g['document_id']+' · Điều '+g['article']+(' khoản '+g['clause'] if g.get('clause') else '')
md=['# Kiểm tra gold dev với DOCX gốc','Đơn vị đếm là câu hỏi. Cột nhãn gốc xét cặp văn bản, Điều/Khoản theo đúng chủ thể và phạm vi của câu. Căn cứ bổ sung được ghi riêng, nên một câu có thể giữ nguyên nhãn gốc và vẫn có thêm căn cứ đúng.',
'## Kết quả',f"Trong 95 câu, **{status['Nhãn phù hợp']}** có nhãn phù hợp với câu hỏi, **{status['Sai Khoản']+status['Nhầm Phụ lục với Điều']}** cần sửa vị trí và **{status['Lệch phạm vi/chủ thể']+status['Nhãn chỉ bao phủ một trường hợp']}** cần thu hẹp hoặc sửa cách hỏi/diễn giải. Đã ghi thêm căn cứ ở **{95-roles['Chưa ghi nhận thêm']} câu**, bao gồm cả căn cứ bổ trợ và căn cứ để sửa nhãn.",
'![Nhãn gốc so với DOCX](gold-docx.png)','![Vai trò của căn cứ bổ sung](additional.png)','## Các câu cần xử lý','| Mã | Nhãn ban đầu | Kết luận | Căn cứ để sửa |','|---|---|---|---|']
for r in data:
 if r['status']==order[0]:continue
 pointers=r['gold_evidence']+r['additional_evidence']
 md.append('| '+' | '.join([r['code'],initial(r),r['status'],r['note']+' '+refs(pointers)])+' |')
md+=['## Cách kiểm tra và sử dụng','Chỉ đọc bản dev viết lại. Dùng chunk_id lịch sử làm manh mối tìm đoạn; kiểm tra tệp DOCX theo SHA-256 trong manifest, dùng bản trích Word để định vị đoạn/trang vật lý, kiểm lại chữ trong word/document.xml sau chuẩn hóa. Nhãn danh sách tự động lấy từ trường list_label của Word. Với câu hỏi địa bàn, kiểm riêng tiêu đề Phụ lục, tên huyện và dòng xã kế tiếp. ¶ là số đoạn trong tệp Word nguồn; trang ghi theo từng tệp, có thể phụ thuộc bản Word.',
'Để tìm thêm căn cứ, dò cụm từ, đối chiếu dẫn chiếu và tìm ứng viên theo TF–IDF từ, cặp từ trên bản trích Word của 22 văn bản. Rà ứng viên theo hành vi, chủ thể, điều kiện và yêu cầu cụ thể. Trường hợp câu hỏi nêu đích danh nghị định, văn bản khác không tự động được coi là đáp án song song. Ở văn bản hợp nhất hoặc đoạn Word chứa nhiều điều, lần theo chính tiêu đề trong nội dung. Danh sách bổ sung là các căn cứ đã xác nhận trong phạm vi rà soát, chưa chứng minh đã tìm hết mọi căn cứ tương đương.',
'Đây là kết quả rà soát hỗ trợ điều phối, chưa được hai người chấm độc lập phân xử. Các căn cứ có điều kiện hoặc chỉ làm rõ một phần không nên tự động đưa vào tập hit tương đương. Việc kiểm hiện diện và ngữ nghĩa trong bộ DOCX không xác nhận hiệu lực hiện hành. Dev và test gốc không được ghi lại; báo cáo này không tính lại Hit@k. Giữ bản này riêng với phiếu vòng 1 để bảo toàn chấm mù.',
'## Đối chiếu đủ 95 câu','Mỗi dòng có đường dẫn tới văn bản, số đoạn, kết luận nhãn gốc và nguồn tìm thêm. Trích đoạn, SHA-256, query_id và bằng chứng phản chứng nằm trong [evidence.json](evidence.json). Dấu — nghĩa là chưa xác nhận căn cứ bổ sung trong lượt rà soát.','| Mã và câu hỏi | Nhãn gốc | Đối chiếu Word | Vai trò và căn cứ tìm thêm |','|---|---|---|---|']
for r in data:
 md.append('| '+' | '.join([r['code']+' · '+r['question'],initial(r),r['status']+'<br>'+refs(r['gold_evidence']),r['additional_role']+'<br>'+refs(r['additional_evidence'])+('<br>'+r['note'] if r['note'] else '')])+' |')
p=dest/'README.md';p.write_text('\n\n'.join(md).replace('|\n\n|','|\n|')+'\n',encoding='utf8')
assert all((dest/urllib.parse.unquote(t)).is_file() for t in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')))
config={'run_id':dest.name,'dev_sha256':hashlib.sha256(Path('data/qa/dev_no_article_numbers_20261203.jsonl').read_bytes()).hexdigest(),'registry_sha256':hashlib.sha256(Path('data/chunks/docx_legal_v1/run_manifest.json').read_bytes()).hexdigest(),'rows':len(data),'primary_status':status,'additional_role_per_question':roles,'evidence_sha256':hashlib.sha256((dest/'evidence.json').read_bytes()).hexdigest()}
(dest/'metrics.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf8')
