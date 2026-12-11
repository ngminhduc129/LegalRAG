from pathlib import Path
import json, hashlib, gzip, base64, csv, math
import numpy as np
out = Path(__file__).resolve().parent
src = Path('output/retrieval/bge_docx_scope_ae1d0446')
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def save(name, data):
    (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
p = read(src/'predictions.json')
q = read(src/'questions.json')
cfg = read(src/'config.json')
corp = Path('data/chunks/docx_legal_v1/all_legal_aware.jsonl')
assert sha(corp)==cfg['corpus_sha256'] and sha(src/'questions.json')==cfg['questions_sha256']
assert len(q)==len(p)==len({r['id'] for r in p})==100
scores={}
ranks=[]
rows=[]
for question,row in zip(q,p,strict=True):
    assert all(row[k]==v for k,v in question.items())
    hits=row['top10']
    assert len({h['chunk_id'] for h in hits})==10 and all(a['score']>=b['score'] for a,b in zip(hits,hits[1:]))
    rank=next((i for i,h in enumerate(hits,1) if (h['document_id'],h['article'])==(row['document_id'],row['article'])),None)
    assert rank==row['rank_of_gold_in_top10']
    if row['group']=='labor':
        ranks.append(rank)
    scores.setdefault(row['group'],[]).append(hits[0]['score'])
    rows.append(dict(id=row['id'],group=row['group'],question=row['question'],top1=hits[0],rank=rank))
assert {k:len(v) for k,v in scores.items()}=={'labor':50,'outside':50}
metrics={'hits':{k:sum(r is not None and r<=k for r in ranks) for k in cfg['k']},'denominator':len(ranks),'scores':{g:dict(zip(['min','p25','median','p75','max'],np.percentile(v,[0,25,50,75,100])),mean=float(np.mean(v))) for g,v in scores.items()}}
thresholds=[]
for i in range(math.floor(min(map(min,scores.values()))*40),math.ceil(max(map(max,scores.values()))*40)+1):
    t=i/40
    thresholds.append(dict(threshold=t,correct_outside=sum(s<t for s in scores['outside']),wrong_labor=sum(s<t for s in scores['labor'])))
save('metrics.json',metrics)
save('thresholds.json',thresholds)
save('top1.json',rows)
print(metrics,thresholds)
baseline=next(Path('output/generation/gen_qwen_hybrid_rrf_dev_20261206_2cf419').glob('*colab.py'))
save('config.json',dict(retrieval=cfg,source_predictions_sha256=sha(src/'predictions.json'),generation_template_sha256=sha(baseline),rejection_rule='score < threshold',generation_score_gate=None))
chunks={c['chunk_id']:c for c in map(json.loads,corp.read_text(encoding='utf-8').splitlines())}
inputs={'rows':{'scope':[dict(query_id=r['id'],question=r['question'],chunk_ids=[h['chunk_id'] for h in r['top10'][:5]]) for r in p]},'retrieval':{'method':'bge_m3_dense','config':cfg},'clause_parents':{}}
inputs['chunks']={k:chunks[k] for r in inputs['rows']['scope'] for k in r['chunk_ids']}
raw=json.dumps(inputs,ensure_ascii=False).encode()
encoded=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
template=baseline.read_text(encoding='utf-8')
runner=('from pathlib import Path\nimport hashlib,gzip,json,base64\nrun_id='+repr(out.name)+'\nphase=input_name="scope"\nuse_parent=False\nraw_input=gzip.decompress(base64.b64decode('+repr(encoded)+'))\ninput_sha256=hashlib.sha256(raw_input).hexdigest()\nassert input_sha256=='+repr(hashlib.sha256(raw).hexdigest())+'\ninputs=json.loads(raw_input)\n'+template[template.index('from pathlib import Path',10):])
compile(runner,'scope','exec')
report="""from collections import Counter
for group,prefix in [('labor','L'),('outside','O')]:
    part=[r for r in audit if r['query_id'].startswith(prefix)]
    assert len(part)==50
    claims=[c for r in part for c in r['claims']]
    counts=Counter(c['status'] for c in claims)
    result=dict(questions=len(part),qwen_refused=sum(r['outcome']=='abstained' for r in part),invalid_json=sum(r['outcome']=='invalid_json' for r in part),returned_no_supported_claim=sum(not any(c['status']=='automated_support' for c in r['claims']) for r in part),claim_count=len(claims),claim_status=dict(counts))
    print(group,result)
    write_json(out/f'scope_{group}_metrics.json',result,replace=True)
"""
runner=runner.replace("del nli,nli_tokenizer",report+"\ndel nli,nli_tokenizer").replace("if input_name == 'holdout':","members.extend(['scope_labor_metrics.json','scope_outside_metrics.json'])\n    if input_name == 'holdout':")
compile(runner,'scope','exec')
cells=["from google.colab import drive\ndrive.mount('/content/drive')",runner]
save('scope_t4.ipynb',dict(nbformat=4,nbformat_minor=4,metadata={'accelerator':'GPU','colab':{'gpuType':'T4'},'kernelspec':{'name':'python3','display_name':'Python 3'}},cells=[dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=c.splitlines(True)) for c in cells]))
