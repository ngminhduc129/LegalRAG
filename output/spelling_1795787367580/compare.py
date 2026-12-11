from pathlib import Path
import json,sys,hashlib,unicodedata,collections
out=Path(sys.argv[1])
base=Path('output/bm25_format_1795668240982')
cfg=json.loads((base/'config.json').read_text(encoding='utf-8'))
paths=[Path('output/word_runs/labor_code_45_2019_1210725/all_legal_aware.jsonl'),(base/'pdf_chunks.jsonl').resolve()]
def read(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==cfg['inputs'][str(p)]
    rows=[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    mapping={r['chunk_id']:r for r in rows}
    assert len(mapping)==len(rows)
    return mapping
def norm(s): return ' '.join(unicodedata.normalize('NFC',s or '').split())
a,b=map(read,paths)
fields=['content','article_title','chapter_title','section_title','chapter','section','article','clause','point']
shared=sorted(a.keys()&b.keys())
diff=[]
for k in shared:
    for f in fields:
        x,y=norm(a[k].get(f)),norm(b[k].get(f))
        if x!=y: diff.append(dict(id=k,field=f,docx=x,pdf=y))
extra=[{f:v for f,v in b[k].items() if f in ('chunk_id','content','page_start','article_title','article')} for k in sorted(b.keys()-a.keys())]
m=dict(shared=len(shared),docx_only=sorted(a.keys()-b.keys()),pdf_only=extra,fields=fields,differences=diff,matching_content=sum(norm(a[k]['content'])==norm(b[k]['content']) for k in shared),matching_all=sum(all(norm(a[k].get(f))==norm(b[k].get(f)) for f in fields) for k in shared))
for name,val in [('config',dict(reference='DOCX',inputs={str(p):cfg['inputs'][str(p)] for p in paths},alignment='chunk_id',normalization='NFC and whitespace collapse; case, punctuation, diacritics retained',run_id=out.name)),('metrics',m)]:
    (out/(name+'.json')).write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(m,ensure_ascii=False)[:8000])
