from source import *
for term in ['người lao động nước ngoài phải xuất trình','tiến hành thủ tục đình công','có quyền tiến hành thủ tục','số lượng người tham gia thương lượng','tổ chức đại diện người lao động có quyền','được cấp giấy phép lao động']:
 search([term],'labor_code_2019',4)
for n in [16,20,22,28,53,67,78,83,85]:print(n,Q[n-1]['question'])
for n in [41,124,165,292,399]:
 r=P['tt_19_2021',1,n];prev=[p['text'] for p in allrows if p['doc']=='tt_19_2021' and p['n']<n and re.match(r'^[IVXL]+\.',p['text'])];print(n,prev[-1:] )
