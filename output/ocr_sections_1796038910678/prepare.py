from pathlib import Path
import hashlib,json
out=Path(__file__).parent
prior=Path('output/ocr_legal_labels_1795795082025')
code=(prior/'run.py').read_text(encoding='utf-8-sig')
code=code.replace('from legal_rag.corpus.ocr_labels import recover_label','from legal_rag.corpus.ocr_labels import recover_label, needs_layout_pass, merge_layout_labels\nfrom difflib import SequenceMatcher\nimport pytesseract')
start=code.index('            changes.extend')
end=code.index('            target',start)
code=code[:start]+'''            old_lines = new
            if needs_layout_pass(old_lines):
                layout = load(out/'psm3'/doc/p.name)['text']
                new = merge_layout_labels(old_lines,[s for s in layout.splitlines() if s.strip()])
            for op,i,k,j,m in SequenceMatcher(None,old_lines,new,autojunk=False).get_opcodes():
                if op != 'equal':
                    changes.append(dict(doc=doc,page=page['page'],start=i+1,old=old_lines[i:k],new=new[j:m]))
'''+code[end:]
code=code.replace("    sources = {}", """    pdf = Path(load(Path('output/word_pdf_1795788194670')/doc/'config.json')['pdf'])
    assert sha(pdf)==item['pdf_sha256']
    sources = {}""")
code=code.replace("postprocess_only=True","layout_psm=3,layout_pages=len(list((out/'psm3').glob('*/*.json'))),tesseract=str(pytesseract.get_tesseract_version()) if False else 'see versions.json',layout_inputs={str(p):sha(p) for p in (out/'psm3').glob('*/*.json')}")
(out/'run.py').write_text(code,encoding='utf-8')
