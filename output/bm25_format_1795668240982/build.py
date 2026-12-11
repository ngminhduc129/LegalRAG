import hashlib
import json
import platform
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path

import yaml
from legal_rag.chunking.legal_aware import LegalAwareChunker
from legal_rag.corpus.extractor import extract_pdf_lines
from legal_rag.corpus.registry import DocumentMeta
from legal_rag.parsing.parser import parse_legal_structure
from legal_rag.retrieval.bm25 import BM25Index, TOKENIZER, build_bm25_index

run = Path(sys.argv[1])
def write(name, value):
    with (run / name).open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

word = Path("output/word_runs/labor_code_45_2019_1210725")
control = Path("output/docx_compare_1795667510268")
docx_chunks = word / "all_legal_aware.jsonl"
pdf = control / "same-edition.pdf"
manifest = read(word / "run_manifest.json")
prior = read(control / "metrics.json")["config"]["inputs"]
source = Path(manifest["source"])
assert sha(source) == manifest["source_sha256"] == prior[str(source.relative_to(Path.cwd()))]
assert sha(pdf) == prior[str(pdf)]
params = yaml.safe_load(Path("configs/retrieval/bm25.yaml").read_text(encoding="utf-8"))
assert TOKENIZER == params["tokenizer"]
gold = Path("data/qa/gold_retrieval.jsonl")
rows = [json.loads(line) for line in gold.read_text(encoding="utf-8").splitlines() if line.strip()]
groups = defaultdict(list)
for row in rows:
    normalized = " ".join(unicodedata.normalize("NFC",row["question"]).casefold().split())
    groups[normalized].append(row)
overlap = []
for group in groups.values():
    if len({r["split"] for r in group}) > 1:
        overlap.append({"ids": [{"id":r["id"],"split":r["split"]} for r in group],
                        "exact_text":len({r["question"] for r in group})==1})
write("split_audit.json", {"file":str(gold),"sha256":sha(gold),"normalization":"NFC, casefold, whitespace collapse",
                          "split_counts":dict(Counter(r["split"] for r in rows)),"overlap":overlap})
cfg = {k:manifest["document"][k] for k in ("document_id","document_name","document_number","status")}
meta = DocumentMeta(**cfg,profile=manifest["profile"],expected_articles=manifest["expected_articles"])
parsed = parse_legal_structure(extract_pdf_lines(pdf), meta)
chunks = LegalAwareChunker(meta).chunk(parsed.chunks)
pdf_chunks = run / "pdf_chunks.jsonl"
with pdf_chunks.open("x",encoding="utf-8") as out:
    for c in chunks:
        c["retrieval_eligible"] = c["chunk_type"] != "appendix"
        out.write(json.dumps(c,ensure_ascii=False)+"\n")
write("config.json", dict(run_id=run.name, git_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
      inputs={str(p):sha(p) for p in (docx_chunks,pdf_chunks,source,pdf,gold)},profile=meta.profile,
      strategy="legal_aware",retriever="BM25",k1=params["k1"],b=params["b"],tokenizer=TOKENIZER,
      tokenizer_version=version(TOKENIZER),python=platform.python_version(),seed=None,
      split="dev",k=yaml.safe_load(Path("configs/evaluation.yaml").read_text(encoding="utf-8"))["retrieval_k"]))
counts = {}
for key,path in [("docx",docx_chunks),("pdf",pdf_chunks)]:
    dest=run/(key+"_bm25.pkl")
    build_bm25_index(path,dest,k1=params["k1"],b=params["b"])
    index=BM25Index.load(dest,chunks_path=path,k1=params["k1"],b=params["b"])
    counts[key]={"documents":len(index.documents),"terms":len(index.inverted_index),"sha256":sha(dest)}
write("metrics.json",dict(indexes=counts,split_overlap_groups=len(overlap),retrieval_evaluation="stopped before query execution"))
print(counts, overlap)

