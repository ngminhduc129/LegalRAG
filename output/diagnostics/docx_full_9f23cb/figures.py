from pathlib import Path
import re,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=next(Path('reports/audits').glob('*9f23cb.md'))
s=p.read_text(encoding='utf-8')
out=p.parent/'figures'/ 'docx_full_9f23cb'
out.mkdir(parents=True,exist_ok=True)
def cells(name):
    return [[c.strip() for c in row.strip('|').split('|')][1:] for row in s.splitlines() if row.startswith('| '+name+' |')]
def ratios(name):
    return [[tuple(map(int,m.groups())) for c in row if (m:=re.match(r'(\d+)/(\d+)',c))] for row in cells(name)]
def pct(t):return 100*t[0]/t[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#bdc9cd','text.color':'#18323b','axes.labelcolor':'#334954','xtick.color':'#40555e','ytick.color':'#40555e','figure.facecolor':'white'})
teal,blue,orange,purple='#007e76','#1865a1','#ae5716','#725099'
def base(title,sub):
    f,ax=plt.subplots(figsize=(9,4.75))
    f.subplots_adjust(left=.11,right=.96,top=.79,bottom=.18)
    f.text(.06,.94,title,fontsize=18,weight='bold',va='top')
    f.text(.06,.85,sub,fontsize=10.5)
    ax.set_axisbelow(True)
    return f,ax
def save(f,name): f.savefig(out/(name+'.png'),dpi=175,bbox_inches='tight',pad_inches=.28);plt.close(f)
def bars(ax,labels,values,colors):
    ax.barh(labels,[pct(x) for x in values],color=colors,height=.52)
    ax.invert_yaxis();ax.set_xlim(0,121);ax.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);ax.grid(axis='x',alpha=.2);ax.tick_params(axis='y',length=0)
    for i,x in enumerate(values):ax.text(pct(x)+1.6,i,f'{x[0]}/{x[1]}  ({pct(x):.1f}%)',va='center',fontsize=10)
f,ax=base('Truy xuất đúng văn bản và Điều trên dev','95 câu viết lại  ·  Số câu hit trên 95 được ghi ở đầu mỗi cột')
x=np.arange(4); width=.19
for i,(k,label,col) in enumerate([('minilm','MiniLM',purple),('bm25','BM25',orange),('bge_m3','BGE-M3',blue),('rrf','BM25 + BGE-M3 (RRF)',teal)]):
    v=next(r for r in ratios(k) if len(r)==4)
    pos=x+(i-1.5)*width; b=ax.bar(pos,[pct(t) for t in v],width*.94,color=col,label=label)
    ax.bar_label(b,labels=[str(t[0]) for t in v],padding=3,fontsize=9)
ax.set_xticks(x,['Hit@1','Hit@3','Hit@5','Hit@10']);ax.set_ylim(0,104);ax.set_ylabel('Tỷ lệ câu hit (%)');ax.grid(axis='y',alpha=.2);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=4,frameon=False,fontsize=9);save(f,'retrieval-dev')
f,ax=base('Từ truy xuất đến câu trả lời có căn cứ','Dev viết lại  ·  Mỗi chỉ số dùng cùng mẫu số 95 câu')
v=next(r for r in ratios('dev') if len(r)==4)
bars(ax,['Top 5 có đúng Điều','Qwen có câu trả lời','Còn nhận định có căn cứ','Có căn cứ từ đúng Điều gold'],[v[0],ratios('Qwen có câu trả lời')[0][0],v[1],v[2]],[blue,'#57919d',teal,purple])
f.subplots_adjust(left=.31);save(f,'grounding-dev')
f,ax=base('Trích dẫn trên test gốc','300 câu có nhắc số Điều  ·  Chấm theo từng nhận định Qwen sinh ra')
items=['Đúng mã văn bản của nguồn trong top 5','Quote khớp nguyên văn','NLI hỗ trợ']
bars(ax,['Đúng mã văn bản','Khớp trích dẫn nguyên văn','NLI xác nhận hỗ trợ'],[ratios(k)[0][0] for k in items],[blue,'#57919d',teal])
f.subplots_adjust(left=.30);save(f,'citations-test')
f,ax=base('Ngưỡng điểm top-1 ảnh hưởng đến quyết định từ chối','50 câu lao động và 50 câu ngoài lĩnh vực  ·  Từ chối khi điểm thấp hơn ngưỡng')
data=json.loads(Path('output/diagnostics/scope_abc_4229c317/thresholds.json').read_text(encoding='utf-8'))
for key,label,color,marker in [('correct_outside','Từ chối đúng câu ngoài',teal,'o'),('wrong_labor','Từ chối nhầm câu lao động',orange,'s')]:
    ax.plot([r['threshold'] for r in data],[r[key] for r in data],label=label,marker=marker,color=color,ms=4)
t=next(r for r in data if r['threshold']==.575);ax.axvline(t['threshold'],color='#49616a',ls=':',lw=1)
for k,dy,col in [('correct_outside',-13,teal),('wrong_labor',8,orange)]:
    ax.annotate(f"{t[k]}/50",(t['threshold'],t[k]),xytext=(4,dy),textcoords='offset points',color=col,weight='bold')
ax.set_xlabel('Ngưỡng cosine của kết quả top-1');ax.set_ylabel('Số câu bị từ chối');ax.set_xticks([.35,.45,.525,.575,.65,.725,.775]);ax.set_ylim(-2,53);ax.grid(axis='y',alpha=.2);ax.legend(loc='upper left',frameon=False,fontsize=9);save(f,'threshold-scope')
sections=[('## Retrieval trên dev','retrieval-dev','Hit@k của bốn retriever trên 95 câu dev viết lại'),('## Khi retrieval đúng, bao nhiêu câu còn căn cứ đúng Điều?','grounding-dev','Số câu dev có nguồn đúng và số câu còn căn cứ sau kiểm tra'),('## Test chính thức · Kết quả khôi phục từ log T4','citations-test','Ba bước kiểm tra trích dẫn trên 343 nhận định của test'),('## Phạm vi, từ chối và chất lượng trích dẫn','threshold-scope','Từ chối đúng và từ chối nhầm theo ngưỡng điểm top-1')]
for heading,name,alt in sections:
    ref=f'![{alt}](figures/docx_full_9f23cb/{name}.png)'
    assert s.count(heading+'\n')==1
    if ref not in s:s=s.replace(heading+'\n',heading+'\n\n'+ref+'\n')
p.write_text(s,encoding='utf-8')
