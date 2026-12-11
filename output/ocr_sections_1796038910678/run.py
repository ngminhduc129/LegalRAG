from pathlib import Path
import ast, hashlib, json, runpy, subprocess, sys, unicodedata
from legal_rag.corpus.ocr_labels import recover_label, needs_layout_pass, merge_layout_labels
from difflib import SequenceMatcher
import pytesseract

out = Path(__file__).resolve().parent
raw = Path('output/ocr_raw_docx_1795789670765')
scorer = Path('output/ocr_structure_1795789930032')
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p, obj): p.write_text(json.dumps(obj, ensure_ascii=False, indent=2),encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
cfg = load(raw/'config.json')
rows = load(raw/'metrics.json')['by_document']
changes = []
inputs = []
char_pairs = []
for item, row in zip(cfg['inputs'], rows, strict=True):
    doc = item['document']
    assert doc == row['document']
    pdf = Path(load(Path('output/word_pdf_1795788194670')/doc/'config.json')['pdf'])
    assert sha(pdf)==item['pdf_sha256']
    sources = {}
    hypothesis, reference = [], []
    for name, digest in sorted(item['sources'].items()):
        p = Path(name)
        assert sha(p) == digest
        if p.name.startswith('page-'):
            page = load(p)
            lines = page['text'].splitlines()
            new = [recover_label(line) for line in lines]
            old_lines = new
            if needs_layout_pass(old_lines):
                layout = load(out/'psm3'/doc/p.name)['text']
                new = merge_layout_labels(old_lines,[s for s in layout.splitlines() if s.strip()])
            for op,i,k,j,m in SequenceMatcher(None,old_lines,new,autojunk=False).get_opcodes():
                if op != 'equal':
                    changes.append(dict(doc=doc,page=page['page'],start=i+1,old=old_lines[i:k],new=new[j:m]))
            target = out/'pages'/doc/p.name
            target.parent.mkdir(parents=True,exist_ok=True)
            txt = '\n'.join(new)
            save(target,dict(document_id=doc,page=page['page'],text=txt,source=name))
            sources[str(target)] = sha(target)
            hypothesis.append((page['page'],txt))
        else:
            sources[name] = digest
            if p.suffix=='.json':
                for para in load(p)['paragraphs']:
                    reference.append(' '.join(filter(None,[para.get('list_label'),para['text']])))
    assert sorted(i for i,_ in hypothesis)==list(range(1,row['pages']+1))
    def norm(s): return ' '.join(unicodedata.normalize('NFC',s).split())
    char_pairs.append((doc,norm(' '.join(reference)),norm(' '.join(t for _,t in sorted(hypothesis)))))
    inputs.append({**item,'sources':sources})
save(out/'changes.json',changes)
save(out/'config.json',dict(inputs=inputs,baseline=str(raw),source_config_sha256=sha(raw/'config.json'),git_base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),algorithm_sha256=sha(Path('src/legal_rag/corpus/ocr_labels.py')),engine='tesseract-legal',lang='vie',psm=6,dpi=300,layout_psm=3,layout_pages=len(list((out/'psm3').glob('*/*.json'))),tesseract=str(pytesseract.get_tesseract_version()) if False else 'see versions.json',layout_inputs={str(p):sha(p) for p in (out/'psm3').glob('*/*.json')}))
save(out/'metrics.json',dict(by_document=[dict(document=r['document'],pages=r['pages']) for r in rows]))
for variant, source in [('before',raw),('after',out)]:
    dest=out/variant
    dest.mkdir()
    for name in ['measure.py','measure_article_scope.py']:
        code=(scorer/name).read_text(encoding='utf-8-sig')
        old="base=Path('output/ocr_raw_docx_1795789670765')"
        assert code.count(old)==1
        script=dest/name
        script.write_text(code.replace(old,f'base=Path({str(source)!r})'),encoding='utf-8')
        runpy.run_path(str(script))
    if variant=='before':
        for name in ['metrics.json','article_clause_point.json']:
            a,b=load(dest/name),load(scorer/name)
            assert all(a[k]==b[k] for k in b if k!='run_id')
print('Structure scores verified',flush=True)
tree=ast.parse((raw/'measure.py').read_text(encoding='utf-8-sig'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='distance')
exec(compile(ast.Module(body=[fn],type_ignores=[]),'frozen_distance','exec'))
char=[]
for (doc,a,b),r in zip(char_pairs,rows):
    assert len(a)==r['ref_chars']
    char.append(dict(document=doc,ref_chars=len(a),old_edits=r['edits'],new_edits=distance(a,b)))
save(out/'characters.json',char)
