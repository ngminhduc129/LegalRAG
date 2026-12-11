from source import *
for r in allrows:
 if r['doc']=='tt_10_2020' and ('nội dung chủ yếu của hợp đồng' in norm(r['text']) or 'hội đồng thương lượng' in norm(r['text'])):
  t=r['text'];print('LENGTH',len(t));print([(k,t.casefold().find(k)) for k in ['điều 3.','điều 10.','hỗ trợ các bên','đạt được thỏa thuận','chủ trì','mức lương theo công việc']]); 
  for k in ['hỗ trợ các bên','đạt được thỏa thuận','mức lương theo công việc','chức năng của hội đồng']:
   j=t.casefold().find(k)
   if j>=0:print(t[max(0,j-250):j+240])
for doc,terms in [('nd_12_2022',['lừa gạt','ở lại']),('nd_283_2026',['lừa gạt','ở lại']),('labor_code_2019',['quyền tổ chức và lãnh đạo đình công']),('labor_code_2019',['đại diện thương lượng','đại diện người lao động']),('labor_code_2019',['đối thoại','thương lượng tập thể']),('nd_145_2020',['hợp đồng lao động','giúp việc','đầy đủ thỏa thuận']),('nd_283_2026',['thành viên ban lãnh đạo','buộc','gia hạn'])]:
 print(terms);search(terms,doc,8)
for doc,n in [('nd_12_2022',196),('nd_283_2026',227),('nd_283_2026',295),('nd_283_2026',296),('nd_283_2026',297),('labor_code_2019',1287)]:
 r=P.get((doc,1,n));print(n,r['text'] if r else '-')
