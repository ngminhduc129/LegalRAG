import json,hashlib,subprocess
from pathlib import Path
from importlib.metadata import version
from legal_rag.corpus.registry import resolve_document
from legal_rag.parsing.parser import parse_legal_structure
from legal_rag.chunking.legal_aware import LegalAwareChunker
from legal_rag.retrieval.bm25 import BM25Index,build_bm25_index,TOKENIZER
out=Path(__file__).parent;doc='nd_135_2020';meta=resolve_document(doc)
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
refs=Path('output/word_pdf_1795788194670')/doc
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
wordfile=refs/'word.jsonl'
assert sha(wordfile)==load(refs/'config.json')['word_chunks_sha']
query='Sau khi nghỉ hưu, người lao động bắt đầu hưởng chế độ hưu trí từ ngày nào?'
result={};cfg=dict(query=query,scope='one complete decree, independent indexes, diagnostic question; no development-set score',k=5,k1=1.5,b=.75,seed=None,tokenizer=TOKENIZER,version=version(TOKENIZER),git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs={str(wordfile):sha(wordfile)})
for tag,run in [('DOCX',None),('Raw PDF','ocr_raw_docx_1795789670765'),('Repaired PDF','ocr_sections_verified_1796039221176')]:
 if not run:
  chunks=[json.loads(x) for x in wordfile.read_text(encoding='utf-8').splitlines()];heading=next(x['article_title'] for x in chunks if x['article']=='Điều 3')
 else:
  item=next(v for v in load(Path('output')/run/'config.json')['inputs'] if v['document']==doc)
  lines=[]
  for name,h in sorted(item['sources'].items(),key=lambda kv:Path(kv[0]).name):
   p=Path(name)
   if not p.name.startswith('page-'):continue
   assert sha(p)==h;cfg['inputs'][str(p)]=h;pg=load(p)
   lines.extend(dict(page=pg['page'],text=t,text_source='ocr') for t in pg['text'].splitlines() if t.strip())
  heading=next(x['text'] for x in lines if x['page']==1 and 'Điều 3.' in x['text'])
  parsed=parse_legal_structure(lines,meta);chunks=LegalAwareChunker(meta).chunk(parsed.chunks)
 eligible=[x for x in chunks if x['chunk_type']!='appendix']
 f=out/(tag+'.jsonl');f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in eligible),encoding='utf-8')
 dest=f.with_suffix('.pkl');build_bm25_index(f,dest,k1=1.5,b=.75)
 hits=BM25Index.load(dest).search(query,k=5)
 result[tag]=dict(heading=heading,count=len(eligible),article_chunks=[dict(id=x['chunk_id'],content=x['content']) for x in eligible if x['article']=='Điều 3'],hits=[dict(id=i,score=v,article=x['article'],clause=x.get('clause'),text=x['content'][:140]) for i,v,x in hits])
 print(tag,heading,len(result[tag]['article_chunks']),[(x['article'],x['clause']) for x in result[tag]['hits']],flush=True)
save(out/'config.json',cfg);save(out/'metrics.json',result)
