from pathlib import Path
import json, hashlib, subprocess
from legal_rag.qa.schema import RelevantRef
from legal_rag.evaluation.retrieval import is_relevant
from collections import Counter
w=Path(__file__).parent
out=Path('reports/audits/dev_gold_v2_20261208')
out.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def lines(p):return [json.loads(s) for s in Path(p).read_text(encoding='utf-8').splitlines()]
def save(name,o):(out/name).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
paths=dict(old='data/qa/dev_no_article_numbers_20261203.jsonl',new='data/qa/dev_docx_v2_20261208.jsonl',chunks='data/chunks/docx_legal_v1/all_legal_aware.jsonl',rankings='output/diagnostics/docx_full_9f23cb/retrieval.json',evidence='reports/audits/dev_gold_docx_20261208/evidence.json',vectors=w/'vectors.npz')
old,new=map(lines,[paths['old'],paths['new']])
corpus={c['chunk_id']:c for c in lines(paths['chunks']) if c.get('retrieval_eligible',True)}
cached=read(paths['rankings'])
updated=read(w/'updated.json')
audit=read(paths['evidence'])
models={'bm25':'BM25','mini':'MiniLM','bge':'BGE-M3','rrf':'BM25 + BGE-M3 (RRF)'}
assert len(old)==len(new)==95 and cached['ids'][:95]==[q['id'] for q in new]==[q['id'] for q in old]
rows=[]; ks=[1,3,5,10]; stages=['old','labels_only','final']
for i,(a,b,ev) in enumerate(zip(old,new,audit,strict=True)):
    row=dict(code=b['audit_code'],id=b['id'],old_question=a['question'],question=b['question'],old_gold=a['relevant'],new_gold=b['relevant'],docx_note=ev['note'],models={})
    for model in models:
        before=cached['rankings'][model][i][:10]
        after=updated.get(str(i),{}).get(model,before)[:10]
        scores={}
        for level in ('article','clause'):
            scores[level]={}
            for stage,q,ranking in zip(stages,[a,b,b],[before,before,after]):
                refs=[RelevantRef.from_value(v,'') for v in q['relevant']]
                scores[level][stage]=next((rank for rank,c in enumerate(ranking,1) if is_relevant(corpus[c],refs,level)),None)
        row['models'][model]=dict(ranks=scores,old_top10=before,new_top10=after)
    rows.append(row)
save('per_query.json',rows)
metrics=dict(n=len(rows),ks=ks,models=models,run_id=out.name,base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs={k:{'path':str(p),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()} for k,p in paths.items()},config=dict(corpus_chunks=len(corpus),models_config='output/embeddings/docx_t4_20261206_173353_43588f5c/config.json',k_rrf=60,candidates_per_branch=50,bm25_tokenizer=cached['tokenizer'],seed=42,gpu='Tesla T4',mini_revision='e8f8c211226b894fcb81acc59f3b34ba3efd5f42',bge_revision='5617a9f61b028005a4858fdac845db406aefb181',limits=[256,512]),counts={},paired_at_5={})
for lev in ['article','clause']:
    metrics['counts'][lev]={}
    for model in models:
        ranks=[x['models'][model]['ranks'][lev] for x in rows]
        metrics['counts'][lev][model]={s:[sum((t[s] or 100)<=k for t in ranks) for k in ks] for s in stages}
        if lev=='article':
            metrics['paired_at_5'][model]={direction:[row['code'] for row,t in zip(rows,ranks) if ((t['old'] or 100)<=5,(t['final'] or 100)<=5)==pair] for direction,pair in [('gain',(False,True)),('loss',(True,False))]}
assert {m:c['old'] for m,c in metrics['counts']['article'].items()}==dict(mini=[29,50,57,69],bm25=[46,62,71,83],bge=[57,72,81,89],rrf=[54,71,82,89])
save('metrics.json',metrics)
print(metrics['counts']['article'],metrics['paired_at_5'])
