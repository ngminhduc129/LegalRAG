from pathlib import Path
import json, hashlib, re, unicodedata, subprocess
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from dataclasses import replace
from legal_rag.corpus.registry import load_registry
from legal_rag.parsing.parser import parse_legal_structure
from legal_rag.chunking.legal_aware import LegalAwareChunker
from legal_rag.corpus.extractor import extract_pdf_lines
out=Path('output')/'docx_compare_1795667510268'
docx=next(Path('data/raw').glob('*.docx'))
pdf=out/'same-edition.pdf'
corpus=Path('data/chunks/ocr_rerun_20261115/by_document/labor_code_2019.jsonl')
d=load_registry().get('labor_code_2019')
meta=replace(d,document_id='labor_code_45_2019',document_number='45/2019/QH14',issuer=None,pdf=None)
def norm(v): return ' '.join(unicodedata.normalize('NFC',v).split())
def sh(p): return hashlib.sha256(p.read_bytes()).hexdigest()
with ZipFile(docx) as z:
 root=ET.fromstring(z.read('word/document.xml'))
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
lines=[];page=1
for i,p in enumerate(root.iter(w+'p'),1):
 buf=''
 def flush():
  global buf
  if norm(buf): lines.append(dict(text=norm(buf),page=page,paragraph=i,text_source='docx'))
  buf=''
 for el in p.iter():
  if el.tag==w+'t':buf+=el.text or ''
  elif el.tag==w+'tab':buf+=' '
  elif el.tag==w+'lastRenderedPageBreak' or (el.tag==w+'br' and el.get(w+'type')=='page'):
   flush();page+=1
  elif el.tag in {w+'br',w+'cr'}:flush()
 flush()
def chunk(lines):
 r=parse_legal_structure(lines,meta)
 return LegalAwareChunker(meta).chunk(r.chunks)
def key(c):return tuple(c.get(k) or '' for k in ('article','clause','point','chunk_type'))
def stats(cs):
 return dict(chunks=len(cs),articles=len({c['article'] for c in cs if c.get('article')}),types=dict(Counter(c['chunk_type'] for c in cs)),duplicate_keys=sum((Counter(map(key,cs))-Counter(set(map(key,cs)))).values()))
def diff(a,b):
 x={key(c):c for c in a}; y={key(c):c for c in b}
 common=x.keys()&y.keys()
 changed=sorted(k for k in common if norm(x[k]['content'])!=norm(y[k]['content']))
 examples=[]
 for k in changed:
  if not k[0]:continue
  l=norm(x[k]['content']);r=norm(y[k]['content']);i=next((i for i,(c,d) in enumerate(zip(l,r)) if c!=d),min(len(l),len(r)))
  examples.append([k,l[max(0,i-26):i+65],r[max(0,i-26):i+65]])
  if len(examples)==4:break
 return dict(common=len(common),left_only=sorted(x.keys()-y.keys()),right_only=sorted(y.keys()-x.keys()),different_text=len(changed),examples=examples)
a=chunk(lines);pl=extract_pdf_lines(pdf);b=chunk(pl);c=[json.loads(l) for l in corpus.read_text(encoding='utf-8').splitlines() if l.strip()]
res=dict(run_id=out.name,config=dict(git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),strategy='LegalAwareChunker',pdf_export='Word 16.0 ExportAsFixedFormat',docx_pages='cached OOXML breaks, unverified',pdf_control='embedded text only',key_fields=['article','clause','point','chunk_type'],text_normalization='NFC + whitespace collapse',inputs={str(p):sh(p) for p in [docx,pdf,corpus]}),docx=stats(a),same_edition_pdf=stats(b),existing_corpus=stats(c),same_edition_diff=diff(a,b),corpus_diff=diff(a,c))
(out/'metrics.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
for k,v in res.items():
 if k=='config':continue
 if k.endswith('_diff'):
  print(k,{k:(len(val),val[:4]) if k.endswith('_only') else val for k,val in v.items()})
 else:print(k,v)

