from pathlib import Path
import json, zipfile, hashlib, subprocess
w=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
idx=Path('output/embeddings/docx_t4_20261206_173353_43588f5c')
scope=Path('output/diagnostics/scope_abc_4229c317')
corp=Path('data/chunks/docx_legal_v1/all_legal_aware.jsonl')
dev=Path('data/qa/dev_no_article_numbers_20261203.jsonl')
qa=Path('data/qa/gold_retrieval.jsonl')
template=scope/'scope_resume.py'
s=template.read_text(encoding='utf-8')
base=s[s.index('from pathlib import Path',20):s.index('from collections import Counter\nfor group,prefix')]
tail=s[s.index('del nli,nli_tokenizer'):].replace("    members.extend(['scope_labor_metrics.json','scope_outside_metrics.json'])","    members.append(f'timing_{phase}.json')")
base=base.replace("remaining = {}","started=time.monotonic()\ntorch.cuda.reset_peak_memory_stats()\nremaining = {}")
tail="torch.cuda.synchronize()\nwrite_json(out/f'timing_{phase}.json',dict(seconds=time.monotonic()-started,peak_allocated_bytes=torch.cuda.max_memory_allocated()),replace=True)\n"+tail
(w/'generate.py').write_text(base+tail,encoding='utf-8')
cfg=json.loads((scope/'results/config_scope.json').read_text(encoding='utf-8'))
files={'corpus.jsonl':corp,'dev.jsonl':dev,'qa.jsonl':qa,'scope.json':scope/'results/config_scope.json','bge.pkl':idx/'bge_m3.pkl','mini.pkl':idx/'minilm.pkl','mini.json':idx/'minilm_dev_top10.json','bge.json':idx/'bge_m3_dev_top10.json','bm25.py':Path('src/legal_rag/retrieval/bm25.py'),'chunks.py':Path('src/legal_rag/retrieval/chunks.py'),'generate.py':w/'generate.py'}
lock=dict(run=w.name,git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files={n:sha(p) for n,p in files.items()},generation=cfg,prompt_sha256=hashlib.sha256(cfg['prompt'].encode()).hexdigest(),test_source='qa.jsonl, split=test',threshold=None,rrf_k=60,fetch_k=50)
assert lock['files']['bge.pkl']==cfg['retrieval']['config']['index_sha256']
(w/'lock.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2),encoding='utf-8')
with zipfile.ZipFile(w/'inputs.zip','x',zipfile.ZIP_DEFLATED) as z:
    for n,p in files.items(): z.write(p,n)
    z.write(w/'lock.json','lock.json')
print(sha(w/'inputs.zip'))
