from pathlib import Path
import json,hashlib,platform,pytesseract
from legal_rag.corpus.ocr import get_engine
e=get_engine('tesseract-legal','vie')
d=dict(tesseract=str(pytesseract.get_tesseract_version()),pytesseract=pytesseract.__version__,python=platform.python_version(),vie_sha256=hashlib.sha256((e._tessdata_dir/'vie.traineddata').read_bytes()).hexdigest(),seed=None)
(Path(__file__).parent/'versions.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
