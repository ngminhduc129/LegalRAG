import os,sys,pickle,zipfile,hashlib,json,gc,time,shutil,unicodedata
from pathlib import Path
import torch,numpy as np
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer
from importlib.metadata import version
from collections import Counter
assert 'T4' in torch.cuda.get_device_name()
root=Path('/content/audit_data')
with zipfile.ZipFile('/content/audit_inputs.zip') as z: z.extractall(root)
def read(n): return json.loads((root/n).read_text(encoding='utf-8'))
def lines(n): return list(map(json.loads,(root/n).read_text(encoding='utf-8').splitlines()))
def save(n,x): (root/n).write_text(json.dumps(x,ensure_ascii=False),encoding='utf-8')
lock=read('lock.json')
for name,digest in lock['files'].items(): assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
all_chunks=lines('corpus.jsonl')
chunks=[c for c in all_chunks if c.get('retrieval_eligible',True)]
ids=[c['chunk_id'] for c in chunks]
byid=dict(zip(ids,chunks,strict=True))
dev=lines('dev.jsonl'); test=[q for q in lines('qa.jsonl') if q['split']=='test']
assert len(dev)==95 and len(test)==300 and len(set(ids))==5439==len(ids)
questions=dev+test
rankings={}
stats={}
from transformers.utils import logging
logging.set_verbosity_error()
nb=read('scope.json')
for name,model,rev,limit in [('mini','sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2','e8f8c211226b894fcb81acc59f3b34ba3efd5f42',256),('bge','BAAI/bge-m3',nb['retrieval']['config']['revision'],512)]:
    idx=pickle.loads((root/(name+'.pkl')).read_bytes()); assert idx['doc_ids']==ids
    vectors=idx['embeddings']
    norms=np.linalg.norm(vectors,axis=1)
    assert np.isfinite(vectors).all() and np.allclose(norms,1,atol=1e-5)
    tokenizer=AutoTokenizer.from_pretrained(model,revision=rev)
    text=[' '.join([str(c[k]) for k in ('chapter','section','article','article_title') if c.get(k)]+([f"Khoản {c['clause']}"] if c.get('clause') else [])+([f"Điểm {c['point']}"] if c.get('point') else [])+[c['content']]) for c in chunks]
    lengths=tokenizer(text,truncation=False,return_length=True,verbose=False)['length']
    stats[name]=dict(lengths=np.percentile(lengths,[50,95,100]).tolist(),over=sum(v>limit for v in lengths),norm=[float(norms.min()),float(norms.max())],dim=vectors.shape[1])
    if name=='mini':
        rankings[name]=[[h[0] for h in r['hits']] for r in read('mini.json')]
    else:
        encoder=SentenceTransformer(model,revision=rev,device='cuda')
        encoder.max_seq_length=limit
        qvec=encoder.encode([q['question'] for q in questions],normalize_embeddings=True,batch_size=4,show_progress_bar=False)
        rankings[name]=[[ids[i] for i in row] for row in np.argsort(-(qvec@vectors.T),axis=1,kind='stable')[:,:50]]
        del encoder
    del idx,vectors,tokenizer
    gc.collect();torch.cuda.empty_cache()
pkg=root/'legal_rag/retrieval'; pkg.mkdir(parents=True,exist_ok=True)
for n in ('bm25','chunks'): shutil.copyfile(root/(n+'.py'),pkg/(n+'.py'))
sys.path.insert(0,str(root))
from legal_rag.retrieval.bm25 import BM25Index,TOKENIZER
assert TOKENIZER=='underthesea'
bm=BM25Index(); bm.add_documents([dict(c,content=unicodedata.normalize('NFC',c['content'])) for c in chunks])
rankings['bm25']=[[item[0] for item in bm.search(unicodedata.normalize('NFC',q['question']),50)] for q in dev]
rankings['rrf']=[]
for a,b in zip(rankings['bm25'],rankings['bge']):
    scores=Counter()
    for ranking in (a,b):
        for rank,cid in enumerate(ranking,1): scores[cid]+=1/(60+rank)
    rankings['rrf'].append(sorted(scores,key=scores.get,reverse=True)[:10])
save('retrieval.json',dict(stats=stats,rankings=rankings,tokenizer=[TOKENIZER,version(TOKENIZER)],ids=[q['id'] for q in questions],gpu=torch.cuda.get_device_name()))
jobs={}
for split,qs,rs in [('dev',dev,rankings['bge']),('test',test,rankings['bge'][len(dev):])]:
    rows=[dict(query_id=q['id'],question=q['question'],chunk_ids=r[:5]) for q,r in zip(qs,rs)]
    jobs[split]=dict(rows={split:rows},chunks={i:byid[i] for r in rows for i in r['chunk_ids']},clause_parents={},retrieval=dict(method='bge_m3_dense',index_sha256=lock['files']['bge.pkl']))
    save(split+'_inputs.json',jobs[split])
print('RETRIEVAL_READY',flush=True)
