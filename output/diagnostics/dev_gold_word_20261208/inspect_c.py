from source import *
for i in [37,39,47,52,59,61,63,65,66,68,75,76,78,79,82,84,86,89,90]:
 q=Q[i-1];c=byid.get(q['notes'].split()[3]);print(i,q['question'])
 if c:
  a=c['word_start'];nn=a['paragraph']; doc=c['document_id']
  for r in allrows:
   if r['doc']==doc and r['part']==a['part'] and (nn-1<=r['n']<=nn+1 or (i in (65,75) and nn+1<r['n']<=nn+4)):print(r['n'],r['text'][:390])
for n in [76,77,285,292,875,954,981,1037,1177]:
 r=P['nd_283_2026',1,n];print(n,r['text'][:1400])
