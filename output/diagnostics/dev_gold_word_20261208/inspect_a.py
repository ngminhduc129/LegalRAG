from source import *
for i in range(95):
 q=Q[i]; k=q['notes'].split()[3]; c=byid.get(k)
 if not c: print('MISSING',i+1,k); continue
 a=c['word_start']; r=P[(c['document_id'],a['part'],a['paragraph'])]
 g=q['relevant'][0]
 if (r['art']!=str(g['article']) or (g.get('clause') and r['cl']!=str(g['clause']))):print('DIFF',i+1,g,r['n'],r['art'],r['cl'],r['text'][:95])
show('nd_12_2022',609,623)
search(['quỹ hỗ trợ việc làm ngoài nước'],'nd_12_2022',18)
search(['huyện đắk mil'],'tt_19_2021');search(['huyện tuần giáo'],'tt_19_2021')
search(['nhà cung cấp eContract là'],'nd_337_2025')
