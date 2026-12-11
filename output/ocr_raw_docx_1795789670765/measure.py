from pathlib import Path
from collections import Counter
import sys,hashlib,json,unicodedata,subprocess,platform
from legal_rag.corpus.ocr import TesseractEngine,ocr_page
import fitz
audit=Path('output/word_pdf_1795788194670')
cache=Path('data/ocr')
out=Path(__file__).resolve().parent
src=Path('output/word_sources_1795787771455')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,v):(out/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).split())
def distance(a,b):
 if len(a)>len(b):return distance(b,a)
 if not a:return len(b)
 peq={}
 for i,c in enumerate(a):peq[c]=peq.get(c,0)|(1<<i)
 last=1<<(len(a)-1);pv=-1;mv=0;score=len(a)
 for c in b:
  eq=peq.get(c,0);xv=eq|mv;xh=(((eq&pv)+pv)^pv)|eq
  ph=mv|~(xh|pv);mh=pv&xh;score+=bool(ph&last)-bool(mh&last)
  ph=(ph<<1)|1;mh<<=1;pv=mh|~(xv|ph);mv=ph&xv
 return score
sys.path.insert(0,'tests/cer')
from compute_cer import levenshtein
import random
rng=random.Random(42)
for _ in range(100):
 a,b=[''.join(rng.choices('đoá A',k=rng.randrange(24))) for j in range(2)]
 assert distance(a,b)==levenshtein(a,b)
rows=[];inputs=[];extra=[]
for status in load(Path('data/chunks/ocr_rerun_20261115/corpus_status.json'))['documents']:
 doc=status['document_id'];d=audit/doc
 if not (d/'config.json').exists() or not status['pages_ocr_used']:continue
 cfg=load(d/'config.json');pdf=Path(cfg['pdf']);digest=sha(pdf);assert digest==cfg['pdf_hash']
 ref=[];hyp=[];sources={}
 for i,part in enumerate(cfg['parts'],1):
  word=src/part['file'];assert sha(word)==part['sha256']
  pp=d/f'part{i}.json';sources[str(pp)]=sha(pp);sources[str(word)]=part['sha256']
  for r in load(pp)['paragraphs']:
   ref.append(((r['list_label']+' ') if r.get('list_label') else '')+r['text'])
 with fitz.open(pdf) as f:pages=len(f)
 for page in range(1,pages+1):
  p=cache/doc/'7667ff02239e'/f'page-{page:03d}.json'
  if not p.exists():
   engine=TesseractEngine(lang='vie',psm=6)
   obj=ocr_page(pdf,page,engine,out/'new_ocr',doc,dpi=300)
   p=next((out/'new_ocr'/doc).glob(f'*/page-{page:03d}.json'))
   import pytesseract
   extra.append(dict(document=doc,page=page,tesseract=str(pytesseract.get_tesseract_version()),lang_sha256=sha(Path('data/ocr/tessdata/vie.traineddata'))))
  else:obj=load(p)
  assert (obj['document_id'],obj['page'],obj['engine'],obj['dpi'],obj['psm'],obj['lang'],obj['pdf_sha256'])==(doc,page,'tesseract',300,6,'vie',digest[:16])
  sources[str(p)]=sha(p);hyp.append(obj['text'])
 a=norm(' '.join(ref));b=norm(' '.join(hyp))
 edits=distance(a,b)
 row=dict(document=doc,number=cfg['source']['document_number'],pages=pages,ref_chars=len(a),ocr_chars=len(b),edits=edits,accuracy=1-edits/len(a))
 rows.append(row);inputs.append(dict(document=doc,pdf_sha256=digest,sources=sources));print(doc,len(a),edits,round(row['accuracy']*100,2),flush=True)
tot={k:sum(r[k] for r in rows) for k in ('ref_chars','ocr_chars','edits','pages')}
tot['CER']=tot['edits']/tot['ref_chars'];tot['one_minus_CER']=1-tot['CER']
save('config.json',dict(git_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs=inputs,additional_ocr=extra,source_run=audit.name,selection='All paired documents with any OCR in the PDF baseline. All PDF pages for each selected document.',metric='Exact Levenshtein per entire document after NFC and whitespace collapse. Word main-story paragraph text and rendered list labels, in source part order. All case, punctuation and numbers retained. Sum document edit counts / sum reference chars. No parser, chunking, page alignment or boilerplate removal.'))
save('metrics.json',dict(run_id=out.name,documents=len(rows),overall=tot,by_document=rows))
print(tot)

