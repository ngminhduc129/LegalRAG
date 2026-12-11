from source import *
for i in range(95):
 q=Q[i];c=byid.get(q['notes'].split()[3])
 if not c:continue
 a=c['word_start'];r=P[c['document_id'],a['part'],a['paragraph']]
 print(i+1,r['n'],r['art'],r['cl'],r['text'][:125])
