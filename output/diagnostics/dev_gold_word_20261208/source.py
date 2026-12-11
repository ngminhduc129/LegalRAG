from pathlib import Path
import json,re,hashlib,unicodedata as u,zipfile,xml.etree.ElementTree as et
from collections import defaultdict
root=Path.cwd()
W=Path(__file__).resolve().parent
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def lines(p):return list(map(json.loads,Path(p).read_text(encoding='utf8').splitlines()))
def norm(s):return ' '.join(u.normalize('NFC',s).casefold().split())
def bare(s):return ''.join(c for c in u.normalize('NFD',norm(s)).replace('đ','d') if not u.combining(c))
docs=load('data/chunks/docx_legal_v1/run_manifest.json')['documents']
Q=lines('data/qa/dev_no_article_numbers_20261203.jsonl')
P={};orig={};allrows=[]
ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for doc,d in docs.items():
 art=cl=None
 for part,f in enumerate(d['parts'],1):
  path=root/'data/raw/docx'/f['file']; key=f['sha256'];assert hashlib.sha256(path.read_bytes()).hexdigest()==key
  with zipfile.ZipFile(path) as z: tree=et.fromstring(z.read('word/document.xml'))
  xmlpars=[''.join(n.text or '' for n in par.iter(ns+'t')) for par in tree.iter(ns+'p')]
  orig[doc,part]=' '.join(bare(s) for s in xmlpars)
  records=load(root/'output/docx_layout_migration_20261207'/(key+'.json'))['paragraphs']
  for p in records:
   text=u.normalize('NFC',p['text']).strip(); label=(p.get('list_label') or '').strip()
   v=norm(label+' '+text) if bare(label).startswith('dieu') else norm(text); ma=re.match(r'^(?:[“"])?điều\s+(\d+[a-zđ]?)\s*[.:]',v)
   if ma:art=ma[1];cl=None
   mc=re.match(r'^(\d+)\s*[.)]\s',norm(label+' '+text))
   if mc:cl=mc[1]
   r=dict(doc=doc,part=part,n=p['paragraph'],file=f['file'],text=text,label=label,art=art,cl=cl,page=p['page_start'])
   P[doc,part,r['n']]=r;allrows.append(r)
C=lines('data/chunks/docx_legal_v1/all_legal_aware.jsonl')
byid={r['chunk_id']:r for r in C}
def show(doc,a,b,part=1):
 for r in allrows:
  if r['doc']==doc and r['part']==part and a<=r['n']<=b:print(r['n'],r['art'],r['cl'],r['text'][:210])
def search(terms,doc=None,n=20):
 hits=[r for r in allrows if (not doc or r['doc']==doc) and all(bare(x) in bare(r['text']) for x in terms)]
 for r in hits[:n]:print(r['doc'],r['part'],r['n'],r['art'],r['cl'],r['text'][:230])

