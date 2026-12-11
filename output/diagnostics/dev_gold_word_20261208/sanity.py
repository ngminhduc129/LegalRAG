from source import *
for i in [4,28,39,43,46,52,59,61,65,67,72,76,77,78,80,81,85,86,88,89,90]:
 q=Q[i-1];c=byid[q['notes'].split()[3]];a=c['word_start'];r=P[c['document_id'],a['part'],a['paragraph']]; pre=[p for p in allrows if p['doc']==r['doc'] and p['part']==r['part'] and p['art']==r['art'] and p['n']<=r['n']]
 print(i,' ', ' | '.join([p['text'][:125] for p in pre[:1]+[p for p in pre if re.match(r'^'+str(r['cl'])+r'\.',p['text'])][-1:]+[r]]))
