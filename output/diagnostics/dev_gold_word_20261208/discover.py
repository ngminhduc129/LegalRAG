from source import *
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
import numpy as np
V=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,max_df=.9)
mat=V.fit_transform([norm(r['text'])[:6500] for r in allrows])
candidates={}
for i,q in enumerate(Q,1):
 g=q['relevant'][0];k=q['notes'].split()[3];c=byid.get(k,{})
 v=(V.transform([norm(q['question'])])@mat.T).toarray()[0]
 order=np.argsort(-v);seen=set();sel=[]
 for j in order:
  r=allrows[j]; key=(r['doc'],r['art'],r['cl'])
  if key==(g['document_id'],str(g['article']),g.get('clause')) or key in seen or not r['art']:continue
  if len(r['text'])<22:continue
  seen.add(key);sel.append(r)
  if len(sel)==10:break
 candidates[i]=sel
 print(i,'; '.join(f"{r['doc']}¶{r['n']} {r['text'][:75]}" for r in sel[:2]))
(W/'candidates.json').write_text(json.dumps(candidates,ensure_ascii=False),encoding='utf8')
