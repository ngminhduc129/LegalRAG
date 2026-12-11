import sys,re,requests,concurrent.futures
from pathlib import Path
from urllib.parse import unquote
out=Path(__file__).parent
def get(pair):
 key,url=pair
 r=requests.get(url,timeout=30);print(key,r.status_code)
 (out/(key+'.html')).write_bytes(r.content)
 for x in re.findall(r"""[^\s'"<>]{1,300}\.docx?(?:[?][^\s'"<>]*)?""",unquote(r.text),re.I):
  print(key,x[:350])
with concurrent.futures.ThreadPoolExecutor() as e:list(e.map(get,zip(sys.argv[1::2],sys.argv[2::2])))
