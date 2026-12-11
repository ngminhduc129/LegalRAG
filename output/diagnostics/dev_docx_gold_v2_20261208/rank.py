from pathlib import Path
import json, pickle, unicodedata
from collections import Counter
import numpy as np
from legal_rag.retrieval.bm25 import BM25Index
w=Path(__file__).parent
v=np.load(w/'vectors.npz')
lines=lambda p:list(map(json.loads,Path(p).read_text(encoding='utf-8').splitlines()))
old=lines('data/qa/dev_no_article_numbers_20261203.jsonl')
new=lines('data/qa/dev_docx_v2_20261208.jsonl')
chunks=[c for c in lines('data/chunks/docx_legal_v1/all_legal_aware.jsonl') if c.get('retrieval_eligible', True)]
ids=[c['chunk_id'] for c in chunks]
assert len(ids)==5439
positions=[int(x)-1 for x in v['ids']]
assert positions==[i for i,(a,b) in enumerate(zip(old,new)) if a['question']!=b['question']]
r=json.loads(Path('output/diagnostics/docx_full_9f23cb/retrieval.json').read_text(encoding='utf-8'))['rankings']
bm=BM25Index.load(Path('data/indexes/bm25/docx_legal_v1/bm25_index.pkl'))
def lexical(q):return [x[0] for x in bm.search(unicodedata.normalize('NFC',q),50)]
if bm.doc_ids!=ids or any(lexical(old[i]['question'])!=r['bm25'][i] for i in positions):
    bm=BM25Index()
    bm.add_documents([dict(c,content=unicodedata.normalize('NFC',c['content'])) for c in chunks])
assert all(lexical(old[i]['question'])==r['bm25'][i] for i in positions)
updated={i:{'bm25':lexical(new[i]['question'])} for i in positions}
for name,file in [('mini','minilm.pkl'),('bge','bge_m3.pkl')]:
    with (Path('output/embeddings/docx_t4_20261206_173353_43588f5c')/file).open('rb') as f:
        cache=pickle.load(f)
    assert list(cache['doc_ids'])==ids
    for i,order in zip(positions,np.argsort(-(v[name]@cache['embeddings'].T),axis=1,kind='stable')):
        updated[i][name]=[ids[j] for j in order[:50]]
for i,row in updated.items():
    scores=Counter()
    for name in ['bm25','bge']:
        for j,cid in enumerate(row[name],1):
            scores[cid]+=1/(60+j)
    row['rrf']=sorted(scores,key=scores.get,reverse=True)[:10]
(w/'updated.json').write_text(json.dumps(updated,ensure_ascii=False),encoding='utf-8')
print('verified and ranked',len(updated))
