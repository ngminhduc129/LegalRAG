from pathlib import Path
import requests,re,concurrent.futures,zipfile,io
from urllib.parse import urljoin
out=Path(__file__).parent
root='https://dulieuphapluat.vn'
page=requests.get(root+'/loai-van-ban/thong-tu/bo-noi-vu.html',timeout=35).text
links=re.findall(r'href="([^"]+)"',page)
ids={'q582':'1261004','tt18':'1148573','tt10':'23193'}
for u in links:
 if 'thong-tu-132026tt-bnv' in u: print('SOURCE',u);ids['tt13']=re.search(r'-(\d+)\.html',u)[1];break
def dl(item):
 key,i=item
 u=root+'/van-ban-docx/'+i+'.html'
 r=requests.get(u,timeout=45); print(key,r.status_code,len(r.content),r.headers.get('Content-Type'))
 if zipfile.is_zipfile(io.BytesIO(r.content)):
  (out/(key+'.docx')).write_bytes(r.content)
 else: print(key,r.content[:160])
with concurrent.futures.ThreadPoolExecutor() as e:list(e.map(dl,ids.items()))
