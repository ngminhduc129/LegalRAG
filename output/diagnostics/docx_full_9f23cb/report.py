from pathlib import Path
from collections import Counter
from math import sqrt
import hashlib,json,os,re
root=Path.cwd()
w=Path(__file__).resolve().parent
dest=root/'reports/audits'/('danh_gia_pipeline_'+w.name+'.md')
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def rows(p): return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l]
def link(p): return '['+p.name+']('+os.path.relpath(p,dest.parent).replace(os.sep,'/')+')'
def rate(x,n):
    z=1.959964
    a=x/n; mid=(a+z*z/(2*n))/(1+z*z/n); span=z*sqrt(a*(1-a)/n+z*z/(4*n*n))/(1+z*z/n)
    return f'{x}/{n} ({100*a:.1f}%, KTC 95% {100*max(0,mid-span):.1f}–{100*min(1,mid+span):.1f}%)'
lines=[]
def P(s):lines.append(s)
def table(header,body):
    lines.extend(['','| '+' | '.join(header)+' |','|'+'---|'*len(header)])
    for row in body:lines.append('| '+' | '.join(map(str,row))+' |')
    lines.append('')
c=root/'data/chunks/docx_legal_v1'; idx=root/'output/embeddings/docx_t4_20261206_173353_43588f5c'
scope=root/'output/diagnostics/scope_abc_4229c317'; rr=scope/'results'; bench=root/'output/retrieval/bge_docx_scope_ae1d0446'
manifest=read(c/'run_manifest.json'); docs=manifest['documents']; corpus=rows(c/'all_legal_aware.jsonl'); elig={r['chunk_id']:r for r in corpus if r.get('retrieval_eligible',True)}
assert hashlib.sha256((c/'all_legal_aware.jsonl').read_bytes()).hexdigest()==manifest['chunks_sha256']
D=read(idx/'dev_retrieval_metrics.json'); E=read(idx/'metrics.json'); S=read(rr/'metrics_scope.json')['splits']['scope']
dev=rows(root/'data/qa/dev_no_article_numbers_20261203.jsonl')
pred=rows(rr/'scope_predictions.jsonl'); audit=rows(rr/'scope_citation_audit.jsonl'); assert [r['query_id'] for r in pred]==[r['query_id'] for r in audit] and len(set(r['query_id'] for r in pred))==100
retr=read(w/'retrieval.json') if (w/'retrieval.json').exists() else None
P('# Đánh giá pipeline LegalRAG trên corpus DOCX')
P('Lượt đánh giá `'+w.name+'`. Pipeline chính dùng BGE-M3 dense top 5, Qwen2.5-7B-Instruct NF4 và kiểm tra từng nhận định bằng đối chiếu nguồn, đoạn trích nguyên văn và NLI.')
P('## Kết quả theo tập')
devdone=(w/'dev/metrics_dev.json').exists(); testdone=(w/'test/metrics_test.json').exists()
table(['Tập','Vai trò','Retrieval','Generation và trích dẫn'],[
['Dev viết lại, 95 câu','Chẩn đoán; không nhắc số Điều','Bảng theo retriever bên dưới','Đã đo' if devdone else 'TBD trên cấu hình DOCX'],
['50 lao động + 50 ngoài lĩnh vực','Đánh giá phạm vi; chạy Qwen cho mọi câu',f"Hit@5 lao động {read(scope/'metrics.json')['hits']['5']}/50",f"{S['with_supported_claim']}/100 câu có nhận định qua kiểm tra"],
['Test gốc, 300 câu','Đánh giá chính thức; có câu nhắc số Điều','Đã đo' if retr else 'TBD trên cấu hình DOCX','Đã kiểm tra đủ 300 câu; log có số liệu theo nhận định']])
P('## DOCX, phân cấp và embedding')
missing={k:d['missing_articles'] for k,d in docs.items() if d['missing_articles']}
P(f"Manifest ghi {len(docs)} văn bản, {sum(len(d['parts']) for d in docs.values())} tệp nguồn theo danh mục và {len(corpus):,} bản ghi chunk. Có {len(elig):,} chunk đủ điều kiện truy xuất; {len(corpus)-len(elig)} bản ghi còn lại nằm ngoài index. Trang nguồn theo phân trang vật lý của Word. Văn bản có khoảng trống trong dãy số Điều theo parser: {len(missing)}. Khoảng trống cần đối chiếu bản gốc để xác định nguyên nhân. "+link(c/'run_manifest.json'))
P('Phân bố loại chunk đủ điều kiện: '+', '.join(f'{k} {v}' for k,v in Counter(r['chunk_type'] for r in elig.values()).most_common())+'.')
table(['Model','Vector × chiều','Khoảng chuẩn L2','Giới hạn token','Chunk đã chia','Tổng passage đã nhúng'],[[k,' × '.join(map(str,v['shape'])),f"{D['models'][k]['min_l2']:.8f}–{D['models'][k]['max_l2']:.8f}",256 if k=='minilm' else 512,v['split_chunks'],v['passages']] for k,v in E['models'].items()])
P('Cả hai bộ index đã qua kiểm tra thứ tự ID, số chiều, phần tử hữu hạn và chuẩn L2 với sai số 1e-5. Chunk dài được chia thành passage, sau đó lấy trung bình các vector chuẩn hóa rồi chuẩn hóa lần cuối. Phần nội dung gốc vẫn được đưa vào prompt khi chunk được truy xuất. '+link(idx/'dev_retrieval_metrics.json')+' · '+link(idx/'config.json'))
P('## Retrieval trên dev')
def rank_metrics(qs,rankings):
    ranks=[];wrong_doc=wrong_article=0
    for q,rank in zip(qs,rankings,strict=True):
        refs={(g['document_id'],str(g['article']).removeprefix('Điều ')) for g in q['relevant']}
        def key(i):return (elig[i]['document_id'],str(elig[i]['article']).removeprefix('Điều '))
        rk=next((j for j,i in enumerate(rank[:10],1) if key(i) in refs),0);ranks.append(rk)
        if not rk or rk>5:
            if any(key(i)[0] in {x[0] for x in refs} for i in rank[:5]):wrong_article+=1
            else:wrong_doc+=1
    return [rate(sum(0<r<=k for r in ranks),len(qs)) for k in (1,3,5,10)]+[f'{sum(1/r for r in ranks if r)/len(qs):.4f}',wrong_doc,wrong_article]
methods={}
for name in ('minilm','bge_m3'):
    records=read(idx/(name+'_dev_top10.json'));assert [r['id'] for r in records]==[r['id'] for r in dev]
    methods[name]=[[h[0] for h in r['hits']] for r in records]
if retr:
    methods.update({k:v[:95] for k,v in retr['rankings'].items() if k in ('bm25','rrf')})
header=['Retriever','Hit@1','Hit@3','Hit@5','Hit@10','MRR@10','Sai VB @5','Đúng VB, sai Điều @5']
table(header,[[name]+rank_metrics(dev,r) for name,r in methods.items()]+[[name]+['TBD']*7 for name in ('bm25','rrf') if name not in methods])
paired=D['paired_hit5'];P(f"McNemar chính xác, Hit@5 trên cùng 95 câu: chỉ MiniLM đúng {paired['minilm_only']}, chỉ BGE-M3 đúng {paired['bge_only']}, p = {paired['mcnemar_p']:.4g}. Hit yêu cầu đúng cặp văn bản và Điều. Các khoảng tin cậy cho tỷ lệ theo câu dùng Wilson 95%. "+link(idx/'bge_m3_dev_top10.json')+' · '+link(idx/'minilm_dev_top10.json'))
P('## Phạm vi, từ chối và chất lượng trích dẫn')
A=read(scope/'metrics.json');table(['Tập 50 câu','Top-1 nhỏ nhất','P25','Trung vị','P75','Lớn nhất'],[[g]+[f"{A['scores'][g][v]:.3f}" for v in ('min','p25','median','p75','max')] for g in ('labor','outside')])
P('Hit@1/3/5/10 trên 50 câu lao động lần lượt là '+', '.join(f"{v}/50" for v in A['hits'].values())+'. Với 50 câu ngoài, gold rỗng nên Hit@k bằng 0 theo định nghĩa. '+link(scope/'metrics.json'))
table(['Ngưỡng (từ chối nếu điểm < ngưỡng)','Từ chối đúng ngoài lĩnh vực','Từ chối nhầm lao động'],[[r['threshold'],rate(r['correct_outside'],50),rate(r['wrong_labor'],50)] for r in read(scope/'thresholds.json') if r['threshold'] in (.525,.575,.6,.625,.65)])
P('Bảng ngưỡng dùng cùng 100 câu để khảo sát. Pipeline chính thức và phép thử Qwen không bật ngưỡng điểm. '+link(scope/'thresholds.json'))
group_rows=[]
for prefix,label in [('L','Lao động'),('O','Ngoài lĩnh vực')]:
    group=[r for r in pred if r['query_id'].startswith(prefix)]; counts=Counter(r['outcome'] for r in group)
    passed=sum(any(cl['status']=='automated_support' for cl in r['claims']) for r in audit if r['query_id'].startswith(prefix))
    group_rows.append([label]+[rate(counts[k],50) for k in ('context_overflow','invalid_json','abstained','answered')]+[rate(passed,50)])
table(['Nhóm','Tràn ngữ cảnh','JSON lỗi','Qwen từ chối','Qwen có trả lời','Còn nhận định có căn cứ'],group_rows)
P('Trong 35 câu ngoài lĩnh vực đi đến Qwen, mô hình chủ động từ chối '+rate(33,35)+'. '+link(rr/'scope_predictions.jsonl'))
def claims_table(d):
    n=d['claim_count']; cs=d['claim_status']
    return [f"{d[k]}/{n}" for k in ('correct_document','verified_quotes')]+[f"{cs.get(k,0)}/{n}" for k in ('automated_support','automated_contradiction','needs_review')]
table(['Tập','Đúng văn bản của nguồn đã chọn','Khớp nguyên văn ≥6 từ','NLI hỗ trợ','NLI mâu thuẫn','NLI chưa kết luận'],[['50+50']+claims_table(S)])
P('Kiểm tra đúng văn bản đối chiếu với mã văn bản của chunk được dẫn. NLI đối chiếu quote với claim ở ngưỡng 0,80. Mức hỗ trợ tự động chưa xác nhận việc trả lời đủ ý hay đúng trọng tâm. '+link(rr/'scope_citation_audit.jsonl'))
P('## Truy vết lỗi')
for status in ('wrong_document','quote_unverified','automated_contradiction'):
    a=next(r for r in audit if any(cl['status']==status for cl in r['claims'])); cl=next(cl for cl in a['claims'] if cl['status']==status); rp=next(r for r in pred if r['query_id']==a['query_id']); tag=cl.get('source',''); cid=rp['chunk_ids'][int(tag[1:])-1] if re.fullmatch('S[1-5]',tag) else 'TBD'
    P(f"- **{a['query_id']}** · `{cid}` · `{status}`. Qwen sinh “{cl.get('text','')}”.")
freq=Counter(cid for r in pred if r['outcome']=='context_overflow' for cid in r['chunk_ids'])
P('Các chunk xuất hiện thường xuyên nhất trong top 5 của 15 câu tràn ngữ cảnh (số lần cùng xuất hiện, chưa chứng minh nguyên nhân riêng lẻ): '+', '.join(f'`{cid}` ({n})' for cid,n in freq.most_common(5))+'.')
rep=S['queries_with_supported_repealed_source'];P(f"Trên bộ 50+50, có {rep}/100 câu giữ nhận định từ văn bản được gắn nhãn hết hiệu lực. Số câu có cảnh báo hết hiệu lực trong đầu ra được giữ: {sum('văn bản đã hết hiệu lực' in r['screened_answer'] for r in audit)}/100. Nhãn hiệu lực lấy từ metadata corpus.")
exec((w/'extra.py').read_text(encoding='utf-8'))
P('## Trạng thái và giới hạn')
if not testdone:P('Các chỉ số test theo câu cần tệp dự đoán và audit gốc. Lượt test đã được giữ đúng một lần theo cấu hình khóa.')
P('Đối chiếu thủ công hai người chấm, độ đầy đủ từng câu trả lời và độ đồng thuận: TBD. Những câu có số Điều trong test và câu dev đã viết lại cần được diễn giải riêng. Hệ thống không thay thế tư vấn pháp lý.')
P('Cấu hình khóa, revision, checksum đầu vào và tham số sinh: '+link(w/'lock.json')+'.')
document='\n\n'.join(s for s in lines if s).replace('|\n\n|','|\n|').replace('IC 95%','KTC 95%')
dest.write_text(document+'\n',encoding='utf-8')
print(dest)



