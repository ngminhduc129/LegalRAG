from source import *
for terms,doc in [(['đối thoại','thương lượng','phối hợp'],'labor_code_2019'),(['hội đồng thương lượng tập thể','hỗ trợ'],None),(['hỗ trợ','đạt được thỏa thuận'],None),(['quyền thành lập','gia nhập'],'labor_code_2019'),(['đối thoại','thương lượng','hỗ trợ'],None),(['120 ngày'],'nd_145_2020'),(['phép lao động','phải có'],'labor_code_2019')]:
 print(terms);search(terms,doc,8)
for doc,pr,ns in [('labor_code_2019',1,[519,520,521,522,523,524,525,1200,1213,1270,1285,244,245,246]),('nd_283_2026',1,[229,230,231,232,233,287,288,291,294,295,296,991,988,872,922,953,980]),('nd_12_2022',1,[167,782,783,197,198,209,918,921,922]),('nd_145_2020',1,[201,202,203,204,205]),('tt_19_2021',1,[124,125,165,166,292,293,399,400])]:
 for n in ns:
  r=P.get((doc,pr,n))
  if r:print(doc,n,r['art'],r['cl'],r['text'][:295])
