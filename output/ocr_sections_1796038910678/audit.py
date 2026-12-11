from pathlib import Path
import json,re,difflib,unicodedata
out=Path(__file__).parent
old=Path('output/ocr_legal_labels_1795795082025')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum() or c.isspace()).strip()
rows=[]
for l in (old/'after/differences.jsonl').read_text(encoding='utf-8').splitlines():
 r=json.loads(l)
 if r['side']!='word' or r['level']!='Mục':continue
 doc=r['document'];part,i,_=r['location']
 paras=read(Path('output/word_pdf_1795788194670')/doc/(part+'.json'))['paragraphs']
 pos=next(n for n,x in enumerate(paras) if x['paragraph']==i)
 nexts=[p['text'] for p in paras[pos+1:] if p['text'].strip()]
 title=nexts[0]; article=next((re.match(r'Điều (\d+)\.',t).group(1) for t in nexts if re.match(r'Điều (\d+)\.',t)),None)
 lines=[]
 for p in sorted((old/'pages'/doc).glob('*.json')):
  page=read(p)
  lines.extend((page['page'],j,s) for j,s in enumerate(page['text'].splitlines(),1))
 anchors=[j for j,(_,_,s) in enumerate(lines) if article and re.search(fr'Điều\s+{article}\s*\.',s,re.I)]
 cand={k for j in anchors for k in range(max(0,j-12),j+1)}
 if not cand:cand=range(len(lines))
 def score(j):return difflib.SequenceMatcher(None,fold(title),fold(lines[j][2])).ratio()
 j=max(cand,key=score)
 print(doc,r['path'],title,article,lines[max(0,j-3):j+2])
 rows.append(dict(document=doc,path=r['path'],word_location=r['location'],title=title,next_article=article,ocr_context=lines[max(0,j-4):j+4]))
(out/'audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
