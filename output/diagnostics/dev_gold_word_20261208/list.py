from source import *
dd=load(W/'candidates.json')
for i in range(1,96):
 q=Q[i-1];c=byid.get(q['notes'].split()[3],{}); print(i,' '.join(q['question'].split()[:6]),'|', ' / '.join(f"{r['doc'].replace('labor_code_2019','L').replace('nd_','').replace('tt_','T')}:{r['art']}.{r['cl']}@{r['n']}" for r in dd[str(i)][:5]))
