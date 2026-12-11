from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json, hashlib, sys, subprocess, shutil, traceback
from legal_rag.corpus.registry import load_registry
from legal_rag.corpus.word import _extract,chunk_paragraphs
root=Path(__file__).resolve().parent
src=Path('output/word_sources_1795787771455')
pdfbase=Path('data/chunks/ocr_rerun_20261115')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reg={d.pdf.name:d for d in load_registry().select() if d.pdf}
pairs=[r for r in read(src/'sources.json') if r['files']]
pm=read(pdfbase/'run_manifest.json')
def run(r):
 d=replace(reg[r['pdf']],document_number=r['document_number'])
 dest=root/d.document_id;dest.mkdir(exist_ok=True)
 combined=dict(paragraphs=[],page_count=0); lut={}; hashes=[]
 for i,f in enumerate(r['files'],1):
  p=src/f['docx'];assert sha(p)==f['docx_sha256']
  ext=dest/f'part{i}.json'
  if not ext.exists():
   temp=dest/f'input-{i}.docx';shutil.copyfile(p,temp)
   try:_extract(temp,ext)
   finally:temp.unlink(missing_ok=True)
  extract=read(ext); pp=combined['page_count']; op=max(lut,default=0)
  for row in extract['paragraphs']:
   n=op+row['paragraph']; lut[n]=(i,row['paragraph'],row['page_start'],row['page_end'])
   combined['paragraphs'].append(dict(row,paragraph=n,page_start=pp+row['page_start'],page_end=pp+row['page_end']))
  combined['page_count']+=extract['page_count']
  hashes.append(dict(file=f['docx'],sha256=f['docx_sha256'],version=extract['word_version'],build=extract['word_build'],pages=extract['page_count']))
 chunks,parsed=chunk_paragraphs(combined,d)
 for c in chunks:
  a=lut[c['paragraph_start']];b=lut[c['paragraph_end']]
  c['word_start']={'part':a[0],'paragraph':a[1],'page':a[2]};c['word_end']={'part':b[0],'paragraph':b[1],'page':b[3]}
 jsonl=dest/'word.jsonl';jsonl.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in chunks),encoding='utf-8')
 pdfpath=pdfbase/'by_document'/(d.document_id+'.jsonl');assert sha(d.pdf)==pm['pdf_hashes'][d.document_id]
 save(dest/'config.json',dict(source=r,parts=hashes,document_id=d.document_id,pdf=str(d.pdf),pdf_hash=sha(d.pdf),pdf_chunks=str(pdfpath),pdf_chunks_sha=sha(pdfpath),word_chunks_sha=sha(jsonl),parser_warnings=parsed.warnings))
 print(d.document_id,len(chunks),'OK',flush=True)
def task(r):
 try:run(r)
 except Exception:print(r['pdf'],traceback.format_exc(),flush=True)
if __name__=='__main__':
 save(root/'config.json',dict(run_id=root.name,git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),pdf_run=pm['run_id'],pdf_git=pm['git_commit'],pdf_ocr=pm['ocr_engine'],dpi=pm['dpi'],psm=pm['ocr_psm'],word_strategy='legal_aware',parts='manifest order; parse combined main stories once per document'))
 with ThreadPoolExecutor(2) as pool:list(pool.map(task,pairs))

