import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
folder=Path('reports/audits/dev_gold_v2_20261208')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
m=read(folder/'metrics.json');rows=read(folder/'per_query.json')
n=m['n']; ks=m['ks']; counts=m['counts']['article']
fig,axes=plt.subplots(2,2,figsize=(10,7),sharex=True,sharey=True,layout='constrained')
for ax,(model,name) in zip(axes.flat,m['models'].items()):
    for s,color,style,marker,label in [('old','#996023','--','o','Gold cũ, câu cũ'),('labels_only','#7863a8',':','s','Gold mới, câu cũ'),('final','#007169','-','D','Gold mới, câu đã rà')]:
        ax.plot(ks,[v/n*100 for v in counts[model][s]],style,marker=marker,color=color,label=label,lw=2,markersize=5)
    ax.set(title=name,xticks=ks,ylim=(20,100),ylabel='Hit@k (%)',xlabel='k')
    ax.grid(axis='y',alpha=.25)
fig.suptitle('Truy xuất trên 95 câu dev DOCX',fontsize=16)
fig.legend(*axes.flat[0].get_legend_handles_labels(),loc='outside lower center',ncol=3)
fig.savefig(folder/'hit-at-k.png',dpi=160)
fig,ax=plt.subplots(figsize=(8,3.6),layout='constrained')
for i,(key,name) in enumerate(m['models'].items()):
    group=m['paired_at_5'][key]
    for direction,sign,color in [('gain',1,'#007169'),('loss',-1,'#b65732')]:
        val=len(group[direction])*sign
        ax.barh(i,val,color=color)
        ax.text(val+sign*.12,i,str(abs(val)),ha='left' if sign>0 else 'right',va='center')
ax.set(yticks=range(4),yticklabels=m['models'].values(),title='Câu thay đổi kết quả Hit@5 từ bản cũ sang bản mới',xlabel='Mất hit  ←     Số câu     →  Thêm hit')
from matplotlib.ticker import MaxNLocator,FuncFormatter
ax.xaxis.set_major_locator(MaxNLocator(integer=True));ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos:str(abs(int(v)))))
ax.axvline(0,color='#555',lw=.8); ax.margins(x=.25);fig.savefig(folder/'changed-hits.png',dpi=160)
def ref(r):
    return ', '.join(x['document_id']+' Đ.'+x['article']+(' K.'+x['clause'] if x.get('clause') else '')+(' '+x['point'] if x.get('point') else '')+(' · '+', '.join(x['evidence_chunk_ids']) if x.get('evidence_chunk_ids') else '') for x in r)
report=['# Gold dev theo DOCX và kết quả truy xuất','',f'{n} câu dev. Mỗi ô là số câu trúng / {n}. Một câu trúng khi có ít nhất một căn cứ được chấp nhận trong top k. Đơn vị thông thường là văn bản và Điều. Riêng bốn câu địa bàn cần đúng chunk chứa dòng huyện/xã đã đối chiếu trong Phụ lục. Chỉ số này không đo câu trả lời đủ ý hay hiệu lực pháp lý.','','| Retriever | Bộ chấm | Hit@1 | Hit@3 | Hit@5 | Hit@10 |','|---|---|---:|---:|---:|---:|']
for key,name in m['models'].items():
    for stage,label in [('old','Gold cũ · câu cũ'),('labels_only','Gold mới · câu cũ'),('final','Gold mới · 9 câu đã làm rõ')]:
        report.append('| '+' | '.join([name,label,*map(str,counts[key][stage])])+' |')
report+=['','![Hit theo k](hit-at-k.png)','','![Chuyển trạng thái ở k bằng 5](changed-hits.png)','','## Đối chiếu từng thay đổi','','Chỉ thêm văn bản/Điều trực tiếp trả lời cùng câu hỏi với cùng chủ thể, điều kiện và hệ quả. D003 và D017 nhận Điều đầy đủ vì hai Khoản của cùng Điều bao quát hai trường hợp. Đối với D087, Thông tư dẫn sang Nghị định chứa định nghĩa. D091–D094 dùng Điều 3 làm căn cứ ban hành danh mục và kiểm tra đúng dòng Phụ lục, kể cả khi metadata chunk mang nhãn Điều 5.','','| Mã | Điều chỉnh | Gold cũ | Gold mới |','|---|---|---|---|']
for row in rows:
    if row['new_gold']!=row['old_gold'] or row['old_question']!=row['question']:
        action='Làm rõ phạm vi' if row['old_question']!=row['question'] else ('Thêm căn cứ tương đương' if len(row['new_gold'])>1 else 'Sửa vị trí')
        report.append('| '+' | '.join([row['code'],action,ref(row['old_gold']),ref(row['new_gold'])])+' |')
report+=['','## Chín câu làm rõ phạm vi','']
for row in rows:
    if row['old_question']!=row['question']:
        report+=['- **'+row['code']+'**. Cũ: '+row['old_question']+' Mới: '+row['question']]
report+=['','## Kiểm tra lại','','Cùng 5.439 chunk DOCX và cùng index. Dùng bảng xếp hạng đã lưu cho 86 câu giữ nguyên. Mã hóa chín câu sửa trên Tesla T4 rồi xếp hạng lại cả bốn nhánh. BM25 dùng underthesea, RRF dùng 50 ứng viên mỗi nhánh và hằng số 60. Đã tái hiện toàn bộ 16 ô của bảng cũ. Nhánh giữa chỉ thay nhãn trên cùng thứ hạng, giúp tách ảnh hưởng của việc viết lại câu hỏi. Test gốc không tham gia.','','[Số đếm theo Điều và Khoản, cấu hình và SHA-256](metrics.json) · [Top 10 và hạng trúng từng câu](per_query.json) · [Đoạn DOCX đối chiếu từng mã](../dev_gold_docx_20261208/evidence.json).','','Các kết quả đánh giá khả năng tìm căn cứ trong corpus. Hệ thống không thay thế tư vấn pháp lý.']
(folder/'README.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
