from pathlib import Path
import json, re, sys, csv, hashlib, unicodedata, difflib
from collections import Counter, defaultdict
root=Path(__file__).resolve().parent
pdfroot=Path('data/chunks/ocr_rerun_20261115')
statuses={r['document_id']:r for r in json.loads((pdfroot/'corpus_status.json').read_text(encoding='utf-8'))['documents']}
def norm(t):return ' '.join(unicodedata.normalize('NFC',t or '').split())
def fold(t):return ''.join(c for c in unicodedata.normalize('NFD',t.casefold().replace('đ','d')) if not unicodedata.combining(c))
def words(t):return re.findall(r'[^\W\d_]+',t)
def key(c):return tuple(str(c.get(f) or '') for f in ['article','clause','point','structure_role'])
def loc(c):return {f:c[f] for f in ('chunk_id','page_start','page_end','word_start','word_end') if f in c}
def read(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l]
def group(cs):
 g=defaultdict(list)
 for c in cs:
  if c.get('article') and c['chunk_type']!='appendix':g[key(c)].append(c)
 return g
def nodes(cs):
 out=set()
 for a,b,c,r in group(cs):
  out.add((a,'','',r))
  if b:out.add((a,b,'',r))
  if c:out.add((a,b,c,r))
 return out
def lvl(k):return 'point' if k[2] else 'clause' if k[1] else 'article'
def grams(tokens):
 return {tuple(tokens[i:i+5]) for i in range(len(tokens)-4)}
def index_text(cs):
 inv=defaultdict(list)
 for i,c in enumerate(cs):
  if c['chunk_type']=='appendix':continue
  for gram in grams(re.findall(r'\w+',fold(norm(c['content'])))):inv[gram].append(i)
 return inv
def match(c,others,inv):
 gs=grams(re.findall(r'\w+',fold(norm(c['content']))))
 if not gs:return None
 cnt=Counter(i for gram in gs for i in inv.get(gram,[]))
 if not cnt:return None
 i,hits=cnt.most_common(1)[0];o=others[i]
 return dict(target=loc(o),target_key=key(o),overlap=round(hits/len(gs),4),grams=len(gs),target_excerpt=norm(o['content'])[:240])
def dump(f,obj):f.write(json.dumps(obj,ensure_ascii=False)+'\n')
summary=[]; alltext=Counter(); bylevel=Counter()
assert len(list(root.glob('*/config.json')))==18, 'Wait for all 18 pairs'
out=root/'audit';out.mkdir(exist_ok=False)
with (out/'structural.jsonl').open('w',encoding='utf-8') as st,(out/'text.jsonl').open('w',encoding='utf-8') as tx,(out/'spelling_candidates.jsonl').open('w',encoding='utf-8') as sp:
 for cfgp in sorted(root.glob('*/config.json')):
  cfg=json.loads(cfgp.read_text(encoding='utf-8'));id=cfg['document_id']
  w,p=read(cfgp.parent/'word.jsonl'),read(Path(cfg['pdf_chunks']))
  wg,pg=group(w),group(p); wn,pn=nodes(w),nodes(p);indw,indp=index_text(w),index_text(p)
  row=dict(document=id,number=cfg['source']['document_number'],word=len(w),pdf=len(p),pages=statuses[id]['pages'],ocr_pages=statuses[id]['pages_ocr_used'])
  for side,missing,g,cs,tgt,inv in [('pdf_missing',wn-pn,wg,w,p,indp),('pdf_extra',pn-wn,pg,p,w,indw)]:
   for level in ['article','clause','point']:row[side+'_'+level]=sum(lvl(k)==level for k in missing)
   for k in sorted(missing):
    candidates=g.get(k) or [c for c in cs if key(c)[0]==k[0] and (not k[1] or key(c)[1]==k[1]) and key(c)[3]==k[3]]
    c=candidates[0]
    dump(st,dict(document=id,status=side,level=lvl(k),key=k,source=loc(c),excerpt=norm(c['content'])[:240],candidate=match(c,tgt,inv)))
  counts=Counter()
  for k in sorted(set(wg)|set(pg)):
   x,y=wg.get(k,[]),pg.get(k,[])
   if not x or not y:continue
   if len(x)!=1 or len(y)!=1:
    counts['ambiguous']+=1
    dump(st,dict(document=id,status='ambiguous_key',key=k,word=[loc(c) for c in x],pdf=[loc(c) for c in y]));continue
   x,y=x[0],y[0]
   if x['chunk_type']!=y['chunk_type']:
    counts['type_changes']+=1;dump(st,dict(document=id,status='changed_chunk_type',key=k,word=loc(x),pdf=loc(y),types=[x['chunk_type'],y['chunk_type']]))
   a,b=norm(x['content']),norm(y['content'])
   titlea,titleb=norm(x.get('article_title')),norm(y.get('article_title'))
   counts['paired']+=1
   if titlea!=titleb:counts['different_title']+=1
   if a==b:counts['exact']+=1
   if a==b and titlea==titleb:continue
   counts['different']+=int(a!=b)
   base=dict(document=id,key=k,word=loc(x),pdf=loc(y))
   dump(tx,dict(**base,word_content=a,pdf_content=b,word_title=titlea,pdf_title=titleb))
   if a==b:continue
   aa,bb=words(a),words(b)
   if aa==bb:counts['same_words']+=1;continue
   op=difflib.SequenceMatcher(None,aa,bb,autojunk=False)
   for tag,i,j,u,v in op.get_opcodes():
    if tag!='replace' or j-i!=1 or v-u!=1:continue
    t,h=aa[i],bb[u]
    if t.casefold()==h.casefold():cat='case'
    elif fold(t)==fold(h):cat='accent_or_d'
    elif abs(len(t)-len(h))<=1 and min(len(t),len(h))>=2 and sum(max(jj-ii,vv-uu) for tt,ii,jj,uu,vv in difflib.SequenceMatcher(None,t.casefold(),h.casefold()).get_opcodes() if tt!='equal')==1:cat='one_letter'
    else:continue
    counts[cat]+=1
    dump(sp,dict(**base,category=cat,reference=t,observed=h,word_context=' '.join(aa[max(0,i-4):j+4]),pdf_context=' '.join(bb[max(0,u-4):v+4])))
  for field in ['paired','exact','different','ambiguous','same_words','type_changes','different_title','case','accent_or_d','one_letter']:row[field]=counts[field]
  row['word_appendix']=sum(c['chunk_type']=='appendix' for c in w);row['pdf_appendix']=sum(c['chunk_type']=='appendix' for c in p)
  summary.append(row)
with (out/'by_document.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=summary[0]);writer.writeheader();writer.writerows(summary)
tot={k:sum(r[k] for r in summary) for k in summary[0] if k not in ('document','number')}
(out/'metrics.json').write_text(json.dumps(dict(documents=len(summary),total=tot,by_document=summary,definitions=dict(reference='Word main story, same legal_aware parser',structure='distinct (article, clause, point, structure_role) paths per document, including ancestors; not additive errors',comparison='Body chunks with article; match unique paths only; NFC and whitespace collapse, case and punctuation retained',spelling='Single-token replacements from SequenceMatcher over alphabetic words: case-only, accent/d-only, or one-letter edit. Candidates, not ground-truth OCR errors. Titles, numbers, punctuation, preambles, appendices and ambiguous paths excluded from spelling counts.',candidates='Unmatched paths use highest overlap of accent-insensitive five-token shingles including numbers; supporting evidence only. Page locators keep original part number.')),ensure_ascii=False,indent=2),encoding='utf-8')
print(len(summary),tot)

