from pathlib import Path
import json
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
root=Path('reports/audits'); dst=root/'figures/docx_full_9f23cb'
def rows(p):return list(map(json.loads,Path(p).read_text(encoding='utf8').splitlines()))
chunks={r['chunk_id']:r for r in rows('data/chunks/docx_legal_v1/all_legal_aware.jsonl')}
base='output/diagnostics/docx_full_9f23cb/dev/dev_'
counts=Counter()
for q,p,a in zip(rows('data/qa/dev_no_article_numbers_20261203.jsonl'),rows(base+'predictions.jsonl'),rows(base+'citation_audit.jsonl'),strict=True):
 assert q['id']==p['query_id']==a['query_id']
 refs={(g['document_id'],str(g['article'])) for g in q['relevant']}
 def gold(cid):
  c=chunks[cid];return (c['document_id'],str(c['article']).removeprefix('Điều ')) in refs
 if not any(map(gold,p['chunk_ids'])): k='miss'
 elif p['outcome']!='answered': k=p['outcome']
 else:
  st={c['status'] for c in a['claims'] if c.get('chunk_id') and gold(c['chunk_id'])}
  if 'automated_support' in st:k='pass'
  elif st&{'needs_review','automated_contradiction'}:k='nli'
  elif 'quote_unverified' in st:k='quote'
  elif 'wrong_document' in st:k='doc'
  else:k='unused'
 counts[k]+=1
n=sum(counts.values());assert n==95
hit=n-counts['miss']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':'#203944','axes.labelcolor':'#203944','xtick.color':'#425763','ytick.color':'#203944'})
def chart(keys,labels,den,title,sub,name,colors):
 fig,ax=plt.subplots(figsize=(10,4.7));fig.subplots_adjust(left=.35,right=.92,top=.79,bottom=.12)
 fig.text(.04,.945,title,fontsize=18,weight='bold');fig.text(.04,.865,sub,fontsize=11)
 vals=[counts[k] for k in keys];ax.barh(labels,vals,color=colors,height=.6);ax.invert_yaxis()
 for i,v in enumerate(vals):ax.annotate(f'{v}/{den}  ({100*v/den:.1f}%)',(v,i),xytext=(5,0),textcoords='offset points',va='center')
 ax.set_xlim(0,max(vals)*1.37);ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True);ax.set_xlabel('Số câu');ax.tick_params(length=0)
 for sp in ax.spines.values():sp.set_visible(False)
 fig.savefig(dst/name,dpi=170,bbox_inches='tight',pad_inches=.3);plt.close(fig)
chart(['pass','unused','invalid_json','quote','nli','abstained','doc'],['Còn nhận định hỗ trợ từ Điều gold','Không dẫn chunk thuộc Điều gold','JSON lỗi','Quote từ Điều gold chưa khớp','Quote khớp, NLI chưa xác nhận','Qwen từ chối','Chọn chunk đúng Điều, sai mã văn bản'],hit,'Điều gì xảy ra sau khi top 5 đã có đúng Điều?','Dev viết lại · Mỗi câu thuộc đúng một nhóm theo bước xa nhất đạt được với nguồn gold.','dev-hit-outcomes.png',['#007a70']+['#657e90']*6)
fig,ax=plt.subplots(figsize=(9,5.7));ax.axis('off')
fig.text(.06,.92,'Hai người chấm 95 câu dev như thế nào?',fontsize=19,weight='bold')
fig.text(.06,.85,'Quy trình độc lập cho người A và B · Cùng câu hỏi, khác thứ tự trình bày',fontsize=11)
for i,(title,desc) in enumerate([
 ('1   Đọc câu hỏi và 5 nguồn','Chọn Đủ / Một phần / Thiếu. Ghi nguồn S1–S5 và ý còn thiếu.'),
 ('2   Chốt phiếu vòng 1','Điều phối thu cả hai phiếu trước khi phát vòng 2.'),
 ('3   Đối chiếu Word rồi mở câu trả lời','Chốt các ý chuẩn. Chấm riêng độ đúng và đủ ý của đầu ra Qwen và câu sau lọc.'),
 ('4   So nhãn và phân xử','Tính đồng thuận và Cohen’s κ. Dùng đoạn Word và chunk để giải thích bất đồng.')]):
 y=.70-.203*i
 ax.add_patch(FancyBboxPatch((.024,y),.955,.16,transform=ax.transAxes,boxstyle='round,pad=.009',facecolor=['#e4f2ee','#e4f2ee','#e6eff6','#f6eee2'][i],edgecolor='none'))
 ax.text(.055,y+.105,title,transform=ax.transAxes,weight='bold',fontsize=13);ax.text(.055,y+.041,desc,transform=ax.transAxes,fontsize=10)
fig.savefig(dst/'dev-rating-protocol.png',dpi=170,bbox_inches='tight',pad_inches=.25);plt.close(fig)
p=next(root.glob('*9f23cb.md'));s=p.read_text(encoding='utf8')
for anchor,name,alt in [('## Phép đo cần bổ sung để xác định nguyên nhân','dev-rating-protocol.png','Quy trình chấm độc lập qua hai vòng'),('Bảng này đối chiếu thêm nguồn NLI','dev-hit-outcomes.png','Kết quả kiểm tra tự động trên 81 câu có đúng Điều trong top 5')]:
 im=f'![{alt}](figures/docx_full_9f23cb/{name})'
 if im not in s:
  assert s.count(anchor)==1
  s=s.replace(anchor,(anchor+'\n\n'+im) if anchor.startswith('#') else im+'\n\n'+anchor)
p.write_text(s,encoding='utf8');print(counts)
