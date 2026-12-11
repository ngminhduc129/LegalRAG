from source import *
show('nd_12_2022',616,625);show('nd_145_2020',158,165)
for doc,n in [('nd_283_2026',6),('tt_19_2021',125),('tt_19_2021',166),('tt_19_2021',293),('tt_19_2021',400)]:
 r=P.get((doc,1,n));print(n,r['text'][:240] if r else '')
for i in [37,39,43,44,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,65,76,79,82,84,87]:
 c=byid.get(Q[i-1]['notes'].split()[3]);print(i,c['word_start']['paragraph'],c['content'][:205])
