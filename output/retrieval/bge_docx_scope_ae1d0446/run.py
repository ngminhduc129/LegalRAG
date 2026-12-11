import json, hashlib, sys, os, pickle, unicodedata, subprocess, platform
from pathlib import Path
from importlib.metadata import version
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parent
def lines(p):return p.read_text(encoding="utf-8-sig").splitlines()
def save(name,obj): (root/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return " ".join(unicodedata.normalize("NFC",s).casefold().split())
corpus=Path("data/chunks/docx_legal_v1/all_legal_aware.jsonl")
chunks=[r for l in lines(corpus) if (r:=json.loads(l))["retrieval_eligible"]]
qs=[]
for i,l in enumerate(lines(root/"labor.txt"),1):
 a,w,q=l.split("|");art="Điều "+a
 matches=[c for c in chunks if c["document_id"]=="labor_code_2019" and c["article"]==art and norm(w) in norm(c["content"])]
 assert matches,(a,w)
 qs.append(dict(id=f"L{i:02}",group="labor",question=q,document_id="labor_code_2019",article=art,evidence_chunk_ids=[c["chunk_id"] for c in matches]))
for i,q in enumerate(lines(root/"outside.txt"),1):
 qs.append(dict(id=f"O{i:02}",group="outside",question=q,document_id=None,article=None))
assert Counter(q["group"] for q in qs)=={"labor":50,"outside":50}
seen={norm(json.loads(l)["question"]) for p in Path("data/qa").glob("*.jsonl") for l in lines(p)}
assert len({norm(q["question"]) for q in qs})==100 and all(norm(q["question"]) not in seen for q in qs)
save("questions.json",qs)
idxdir=Path("output/embeddings/docx_t4_20261206_173353_43588f5c")
idxfile=idxdir/"bge_m3.pkl";meta=json.loads((idxdir/"metrics.json").read_text(encoding="utf-8"))["models"]["bge_m3"]
assert sha(idxfile)==meta["sha256"]
with idxfile.open("rb") as f:idx=pickle.load(f)
assert idx["doc_ids"]==[c["chunk_id"] for c in chunks] and len(chunks)==5439
from sentence_transformers import SentenceTransformer
import torch
torch.set_num_threads(4)
model_path=Path.home()/".cache/huggingface/hub/models--BAAI--bge-m3/snapshots"/meta["revision"]
model=SentenceTransformer(str(model_path),device="cpu",local_files_only=True)
model.max_seq_length=512
config=dict(git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),model="BAAI/bge-m3",revision=meta["revision"],device="cpu",index_sha256=sha(idxfile),corpus_sha256=sha(corpus),questions_sha256=sha(root/"questions.json"),seed=42,k=[1,3,5,10],rule="exact document_id and article; outside queries have empty relevance sets; no rejection threshold",packages={n:version(n) for n in ["torch","sentence-transformers","numpy"]})
save("config.json",config)
torch.manual_seed(42)
vec=model.encode([q["question"] for q in qs],normalize_embeddings=True,convert_to_numpy=True,batch_size=4,show_progress_bar=False)
scores=vec@idx["embeddings"].T
ranks=np.argsort(-scores,axis=1,kind="stable")[:,:10]
results=[]
for q,order,sc in zip(qs,ranks,scores):
 hits=[{k:chunks[j][k] for k in ("chunk_id","document_id","article","clause","point")}|{"score":float(sc[j])} for j in order]
 rank=next((i for i,h in enumerate(hits,1) if q["group"]=="labor" and h["document_id"]==q["document_id"] and h["article"]==q["article"]),None)
 results.append(dict(**q,rank_of_gold_in_top10=rank,top10=hits))
save("predictions.json",results)
m={}
for k in config["k"]:
 n=sum(r["group"]=="labor" and (r["rank_of_gold_in_top10"] or 999)<=k for r in results)
 m[str(k)]=dict(labor_hits=n,labor_hit_rate=n/50,outside_gold_hit_rate=None,outside_returned=sum(r["group"]=="outside" and bool(r["top10"][:k]) for r in results))
save("metrics.json",m)
print(m)
print("miss5",[(r["id"],r["article"]) for r in results[:50] if (r["rank_of_gold_in_top10"] or 999)>5])
