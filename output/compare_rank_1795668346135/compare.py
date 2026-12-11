from pathlib import Path
import json, hashlib, unicodedata, sys, subprocess
from collections import Counter
from importlib.metadata import version
from legal_rag.retrieval.bm25 import BM25Index, TOKENIZER

base=Path('output/bm25_format_1795668240982')
out=Path(sys.argv[1])
def read(path): return json.loads(path.read_text(encoding='utf-8'))
def save(name,obj):
    with (out/name).open('x', encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2)
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def normalize(text): return ' '.join(unicodedata.normalize('NFC',text).split())
cfg=read(base/'config.json')
stored=read(base/'metrics.json')['indexes']
for path,digest in cfg['inputs'].items(): assert sha(Path(path))==digest
assert TOKENIZER==cfg['tokenizer'] and version(TOKENIZER)==cfg['tokenizer_version']
rows=[json.loads(l) for l in Path('data/qa/gold_retrieval.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
qs=[r for r in rows if r['split']=='dev' and {a['document_id'] for a in r['relevant']}=={'labor_code_2019'}]
seen={normalize(r['question']).casefold() for r in rows if r['split']!='dev'}
assert all(normalize(r['question']).casefold() not in seen for r in qs)
idx={}
for tag in ('docx','pdf'):
    p=base/(tag+'_bm25.pkl')
    assert sha(p)==stored[tag]['sha256']
    idx[tag]=BM25Index.load(p)
    assert idx[tag].b==cfg['b'] and idx[tag].k1==cfg['k1']
config=dict(cfg,run_id=out.name,index_run=base.name,indexes=stored,query_filter='split=dev and all gold document_ids=labor_code_2019; question text only for search',current_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),query_ids=[r['id'] for r in qs])
save('config.json',config)
docs={tag:{d['chunk_id']:d for d in index.documents} for tag,index in idx.items()}
a,b=docs.values()
shared=a.keys()&b.keys()
structure={'shared':len(shared),'extra_pdf':sorted(b.keys()-a.keys()),'extra_docx':sorted(a.keys()-b.keys()),'counts':{tag:dict(Counter(d['chunk_type'] for d in index.documents)) for tag,index in idx.items()},'different_content':[k for k in sorted(shared) if normalize(a[k]['content'])!=normalize(b[k]['content'])],'different_article_title':[k for k in sorted(shared) if normalize(a[k].get('article_title') or '')!=normalize(b[k].get('article_title') or '')]}
stats={k:dict(same_order=0,same_set_reordered=0,different_set=0,same_order_different_scores=0) for k in cfg['k']}
examples=[]
with (out/'per_query.jsonl').open('x',encoding='utf-8') as handle:
    for r in qs:
        rankings={tag:[{'id':i,'score':s,'article':d.get('article')} for i,s,d in index.search(r['question'],k=max(cfg['k']))] for tag,index in idx.items()}
        for k,t in stats.items():
            l,m=[rank[:k] for rank in rankings.values()]
            u,v=[[d['id'] for d in side] for side in (l,m)]
            status='same_order' if u==v else 'same_set_reordered' if set(u)==set(v) else 'different_set'
            t[status]+=1
            if status=='same_order' and any(i['score']!=j['score'] for i,j in zip(l,m)):t['same_order_different_scores']+=1
            if status!='same_order':examples.append((r['id'],k,status,next((i for i,(a,b) in enumerate(zip(u,v),1) if a!=b),None)))
        handle.write(json.dumps({'id':r['id'],'question':r['question'],'ranking':rankings},ensure_ascii=False)+'\n')
metrics=dict(questions=len(qs),mentions_article=sum('điều ' in r['question'].casefold() for r in qs),structure=structure,at_k=stats,examples=examples)
save('metrics.json',metrics)
print(json.dumps(metrics,ensure_ascii=False)[:3700])

