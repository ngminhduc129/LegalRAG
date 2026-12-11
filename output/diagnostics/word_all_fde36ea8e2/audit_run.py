import json, hashlib, sys, re, unicodedata, zipfile, subprocess, platform
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from legal_rag.parsing import parser
from legal_rag.corpus.word import chunk_paragraphs
from legal_rag.corpus.registry import load_registry

out = Path(sys.argv[1])
corpus = Path(sys.argv[2])
cache = Path(sys.argv[3])
word_dir = Path(sys.argv[4])
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
def save(name, value):
    (out/name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(s):
    return " ".join(unicodedata.normalize("NFC", s or "").split())
def write_row(handle, row):
    handle.write(json.dumps(row, ensure_ascii=False)+"\n")

groups = defaultdict(list)
for chunk in lines(corpus):
    groups[chunk["document_id"]].append(chunk)
registry = {d.document_id:d for d in load_registry().select()}
fields = ["chapter","section","article","clause","point","chunk_type","chapter_title","section_title","article_title"]
manifest = dict(corpus=str(corpus), corpus_sha256=digest(corpus), git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(), python=platform.python_version(), sklearn=sklearn.__version__, fields=fields, normalization="NFC and whitespace only. Exact matches require unique text in document. Fuzzy suggestions by char_wb TF-IDF cosine (3-4), never accepted as exact.", documents={})
summaries = {}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
with (out/"chunks.jsonl").open("x",encoding="utf-8") as detail, (out/"word_unconfirmed.jsonl").open("x",encoding="utf-8") as reverse:
    for doc, rows in groups.items():
        meta = registry[doc]
        parts = sorted(word_dir.glob(meta.pdf.stem+"*.docx"))
        assert parts, doc
        info = {"word_files":{str(p):digest(p) for p in parts}}
        cached = cache/doc
        if (cached/"word.jsonl").exists():
            cfg = read(cached/"config.json")
            assert [digest(p) for p in parts] == [x["sha256"] for x in cfg["parts"]]
            assert digest(cached/"word.jsonl") == cfg["word_chunks_sha"]
            refs = lines(cached/"word.jsonl")
            info.update(reference=str(cached/"word.jsonl"), reference_sha256=cfg["word_chunks_sha"])
        else:
            assert len(parts)==1
            with zipfile.ZipFile(parts[0]) as z:
                tree = ET.fromstring(z.read("word/document.xml"))
            paras = []
            list_count = 0
            for n, p in enumerate(tree.find(W+"body").iter(W+"p"),1):
                value = "".join(x.text or "" if x.tag==W+"t" else " " for x in p.iter() if x.tag in (W+"t",W+"tab",W+"br"))
                if p.find(".//"+W+"numPr") is not None:
                    list_count += 1
                if value.strip():
                    paras.append(dict(paragraph=n,text=norm(value),page_start=1,page_end=1))
            if len(paras)==1:
                from difflib import SequenceMatcher
                flat = norm(paras[0]["text"])
                counts = Counter()
                for row in rows:
                    query = norm(row["content"])
                    pos = flat.find(query) if query else -1
                    if pos >= 0:
                        a, b = pos, pos+len(query)
                        state = "flat_text_exact_structure_unverified"
                    else:
                        tokens = query.split()
                        anchors = [(flat.find(" ".join(tokens[i:i+5])),i) for i in range(max(0,len(tokens)-4))]
                        anchors = [(p,i) for p,i in anchors if p>=0]
                        if anchors:
                            p,i = anchors[len(anchors)//2]
                            a = max(0,p-len(" ".join(tokens[:i]))-40)
                            b = min(len(flat),a+len(query)+100)
                        else:
                            a,b = 0,0
                        state = "flat_text_diff_review"
                    counts[state]+=1
                    write_row(detail,dict(document_id=doc,chunk_id=row["chunk_id"],pdf_pages=[row["page_start"],row["page_end"]],retrieval_eligible=row["retrieval_eligible"],status=state,word_start={"part":1,"paragraph":1,"offset":a},word_end={"part":1,"paragraph":1,"offset":b},ocr_text=row["content"],word_text=flat[a:b]))
                info.update(reference="Single DOCX paragraph. NFC whitespace substring only; structural metadata unverified.")
                manifest["documents"][doc]=info
                summaries[doc]=dict(chunks=len(rows),word_chunks=None,word_without_unique_exact=None,statuses=dict(counts))
                continue
            refs, parsed = chunk_paragraphs(dict(paragraphs=paras,page_count=1),meta)
            for r in refs:
                for bound in ("start","end"):
                    r["word_"+bound] = dict(part=1,paragraph=r["paragraph_"+bound])
            info.update(reference="OOXML body paragraphs incl tables, explicit text labels only",auto_numbered_paragraphs=list_count)
        manifest["documents"][doc] = info
        values = [norm(r["content"]) for r in refs]
        exact = defaultdict(list)
        for j,v in enumerate(values):
            if v:
                exact[v].append(j)
        vec = TfidfVectorizer(analyzer="char_wb",ngram_range=(3,4),dtype=np.float32)
        matrix = vec.fit_transform(values)
        scores = (vec.transform([norm(r["content"]) for r in rows]) @ matrix.T).toarray()
        confirmed = set()
        counts = Counter()
        for i,row in enumerate(rows):
            v = norm(row["content"])
            hits = exact.get(v,[])
            j = hits[0] if hits else int(scores[i].argmax())
            r = refs[j]
            differences = {k:[row.get(k),r.get(k)] for k in fields if norm(row.get(k))!=norm(r.get(k))}
            if len(hits)>1:
                status = "ambiguous_exact"
            elif hits:
                status = "exact_metadata_diff" if differences else "exact_all"
                confirmed.add(j)
            else:
                status = "text_diff_review"
            counts[status]+=1
            write_row(detail,dict(document_id=doc,chunk_id=row["chunk_id"],pdf_pages=[row["page_start"],row["page_end"]],retrieval_eligible=row["retrieval_eligible"],status=status,word_start=r["word_start"],word_end=r["word_end"],exact_candidates=len(hits),cosine=round(float(scores[i,j]),5),metadata_diff=differences,ocr_text=row["content"],word_text=r["content"],word_chunk_id=r["chunk_id"]))
        for j,r in enumerate(refs):
            if j not in confirmed:
                write_row(reverse,dict(document_id=doc,word_chunk_id=r["chunk_id"],word_start=r["word_start"],content=r["content"]))
        summaries[doc]=dict(chunks=len(rows),word_chunks=len(refs),word_without_unique_exact=len(refs)-len(confirmed),statuses=dict(counts))
save("config.json",manifest)
total=Counter()
for s in summaries.values():
    total.update(s["statuses"])
save("metrics.json",dict(total=dict(total),documents=summaries))
print(total, len(groups), flush=True)


