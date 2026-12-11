from pathlib import Path
import json, re, hashlib, unicodedata, collections, sys
from array import array
from itertools import groupby

out=Path(__file__).resolve().parent
base=Path('E:\\LegalRAG\\output\\ocr_sections_verified_1796039221176')
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=load(base/'config.json'); raw=load(base/'metrics.json')
levels=['Chương','Mục','Điều','Khoản','Điểm']
patterns=[r'^chương\s+([ivxlcdm]+|\d+)\b',r'^mục\s+(\d+[a-zđ]?)\b',r'^điều\s+(\d+[a-zđ]?)\s*\.(?=\s|$)',r'^(\d+[a-zđ]?)\s*\.(?=\s|$)',r'^([a-zđ])\s*\)(?=\s|$)']
regex=[re.compile(p,re.I) for p in patterns]
def events(lines):
 path=['']*5; result=[];started=False;stop=None
 for text,loc in lines:
  line=' '.join(unicodedata.normalize('NFC',text).split())
  if started and re.match(r'^(?:Nơi nhận\s*:|Phụ lục(?:\s+[IVXLCDM\d]+)?\s*$)',line,re.I):
   stop=[loc,line];break
  for i,rx in enumerate(regex):
   m=rx.match(line)
   if not m:continue
   if i==2:started=True
   if (i>=3 and not path[2]) or (i==4 and not path[3]):break
   path[i]=m[1].casefold();path[i+1:]=['']*(4-i)
   result.append((i,tuple(path[:i+1]),loc,line[:170]));break
 return result,stop
def align(a,b):
 # Exact LCS with deterministic backtracking. One match per occurrence.
 dp=[array('H',[0])*(len(b)+1)]
 for x in a:
  prev=dp[-1];row=array('H',[0])
  for j,y in enumerate(b,1):row.append(prev[j-1]+1 if x==y else max(prev[j],row[-1]))
  dp.append(row)
 i,j=len(a),len(b);pairs=[]
 while i and j:
  if a[i-1]==b[j-1]:pairs.append((i-1,j-1));i-=1;j-=1
  elif dp[i-1][j]>=dp[i][j-1]:i-=1
  else:j-=1
 return pairs[::-1]
def rates(w,p,m):return dict(word=w,ocr=p,matched=m,recall=m/w if w else None,precision=m/p if p else None,f1=2*m/(w+p) if w+p else None)
sums=[collections.Counter() for _ in levels];tot=collections.Counter();results=[];lookup={s['document']:s for s in cfg['inputs']}
with (out/'differences.jsonl').open('x',encoding='utf-8') as f:
 for doc in raw['by_document']:
  id=doc['document'];paths=lookup[id]['sources'];w=[];o=[]
  def checked(p):
   assert hashlib.sha256(p.read_bytes()).hexdigest()==paths[str(p)]
   return load(p)
  for p in sorted(Path(x) for x in paths if re.fullmatch(r'part\d+\.json',Path(x).name)):
   for r in checked(p)['paragraphs']:
    text=' '.join(filter(None,[r.get('list_label'),r['text']]))
    w.extend((t,[p.stem,r['paragraph'],r['page_start']]) for t in text.splitlines())
  pages=sorted((Path(x) for x in paths if Path(x).name.startswith('page-')),key=lambda p:p.name)
  assert len(pages)==doc['pages']
  for p in pages:
   r=checked(p);o.extend((line,[r['page'],i]) for i,line in enumerate(r['text'].splitlines(),1))
  a,wa=events(w);b,ob=events(o)
  pairs=align([t[1] for t in a],[t[1] for t in b])
  local=align([(t[0],t[1][-1]) for t in a],[(t[0],t[1][-1]) for t in b])
  hits=collections.Counter(a[i][0] for i,j in pairs);cnta=collections.Counter(t[0] for t in a);cntb=collections.Counter(t[0] for t in b)
  for i in range(5):sums[i].update(w=cnta[i],p=cntb[i],m=hits[i])
  tot.update(w=len(a),p=len(b),m=len(pairs),local=len(local))
  results.append(dict(document=id,strict=rates(len(a),len(b),len(pairs)),labels_matched=len(local),word_stop=wa,ocr_stop=ob))
  for side,seq,matched in [('word',a,{i for i,j in pairs}),('ocr',b,{j for i,j in pairs})]:
   for i,(n,key,loc,line) in enumerate(seq):
    if i not in matched:f.write(json.dumps(dict(document=id,side=side,level=levels[n],path=key,location=loc,text=line),ensure_ascii=False)+'\n')
m=dict(run_id=out.name,overall=rates(tot['w'],tot['p'],tot['m']),label_only=rates(tot['w'],tot['p'],tot['local']),per_level={k:rates(v['w'],v['p'],v['m']) for k,v in zip(levels,sums)},by_document=results)
for name,data in [('metrics',m),('config',dict(source_raw_run=str(base),sha256_config=hashlib.sha256((base/'config.json').read_bytes()).hexdigest(),normalization='NFC, collapse whitespace, case-insensitive label detection. Start of paragraph/manual line in Word vs OCR line. Exclude clauses before an article and points without a clause. Stop at first recognized recipients or standalone appendix heading after first article.',patterns=patterns,matching='Exact ordered longest common subsequence within a document. Strict: label, all five ancestor slots up to level, and order. Label-only: level, label, order. Repeated markers count once per occurrence; main text only to detected cutoff. No legal chunker or parser.'))]:
  (out/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:m[k] for k in ['overall','label_only','per_level']},ensure_ascii=False))
print([(r['document'],r['strict']['word'],r['strict']['ocr']) for r in results])

