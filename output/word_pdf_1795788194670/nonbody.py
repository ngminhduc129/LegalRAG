from pathlib import Path
import json,re,unicodedata,difflib
from collections import defaultdict,Counter
root=Path(__file__).resolve().parent
def read(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l]
def norm(t):return ' '.join(unicodedata.normalize('NFC',t or '').split())
def grouping(cs):
 g=defaultdict(list)
 for c in cs:
  if not c.get('article') or c['chunk_type']=='appendix':
   g[(c['chunk_type'],norm(c.get('appendix_title')),norm(c.get('chapter')),norm(c.get('section')))].append(c)
 return g
def item(c):return {k:v for k,v in c.items() if k in ('chunk_id','content','word_start','word_end','page_start','page_end')}
counts=Counter()
with (root/'audit/nonbody.jsonl').open('x',encoding='utf-8') as out:
 for cp in sorted(root.glob('*/config.json')):
  cfg=json.loads(cp.read_text(encoding='utf-8'));doc=cfg['document_id']
  w=grouping(read(cp.parent/'word.jsonl'));p=grouping(read(Path(cfg['pdf_chunks'])))
  for k in sorted(w.keys()|p.keys()):
   a=w[k];b=p[k]
   if len(a)==len(b)==1:
    status='exact' if norm(a[0]['content'])==norm(b[0]['content']) else 'different'
   else:status='unpaired_or_ambiguous'
   counts[status]+=1
   out.write(json.dumps(dict(document=doc,key=k,status=status,word=list(map(item,a)),pdf=list(map(item,b))),ensure_ascii=False)+'\n')
(root/'audit/nonbody_metrics.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')

