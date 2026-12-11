from pathlib import Path
import json,re
from legal_rag.corpus.ocr import get_engine,render_page
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import io,pytesseract
out=Path(__file__).parent
old=Path('output/ocr_legal_labels_1795795082025')
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def candidate(lines):
 return any(sum(c.isalpha() for c in s)>=5 and sum(c.isupper() for c in s)>=.8*sum(c.isalpha() for c in s) and any(re.match(r'\W*Đi[ềê]u\s*\d+',x,re.I) for x in lines[i+1:i+9]) for i,s in enumerate(lines))
eng=get_engine('tesseract','vie')
def process(p):
 doc=p.parent.name
 dest=out/'psm3'/doc/p.name
 if dest.exists():return
 obj=get(p)
 if not candidate(obj['text'].splitlines()):return
 cfg=get(Path('output/word_pdf_1795788194670')/doc/'config.json')
 img=Image.open(io.BytesIO(render_page(cfg['pdf'],obj['page'],300)))
 txt=pytesseract.image_to_string(img,lang='vie',config='--psm 3')
 dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text(json.dumps(dict(text=txt),ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(process,sorted((old/'pages').glob('*/*.json'))))
