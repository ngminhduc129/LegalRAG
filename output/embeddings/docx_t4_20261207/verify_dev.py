from pathlib import Path
import hashlib, json, math, pickle, sys, zipfile
import numpy as np
from legal_rag.retrieval.chunks import fingerprint, load_chunks
from legal_rag.evaluation.retrieval import evaluate_retrieval, is_relevant
from legal_rag.qa.schema import load_qa

archive = Path(sys.argv[1]).resolve()
dest = archive.with_suffix("")
def read(name):
    return json.loads((dest/name).read_text(encoding="utf-8"))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(Path(n).name == n and ':' not in n for n in z.namelist())
    if dest.exists():
        for name in z.namelist():
            assert (dest/name).read_bytes()==z.read(name)
    else:
        dest.mkdir()
        z.extractall(dest)
cfg, raw = read("config.json"), read("metrics.json")
src = Path(cfg["corpus"])
assert cfg["sha256"] == hashlib.sha256(src.read_bytes().replace(b"\r\n",b"\n")).hexdigest() and "T4" in cfg["gpu"]
chunks = load_chunks(src)
by_id = {c["chunk_id"]:c for c in chunks}
assert len(by_id)==len(chunks)==5439
qa = Path("data/qa/dev_no_article_numbers_20261203.jsonl")
records = load_qa(qa,split="dev")
assert sha(qa)=="3422309f5c9a006c792b3558ee9cabb912e44a907fc93cae5f3062ec62b6c0da"
assert len(records)==95 and not any(q.mentions_article_number for q in records)
summary=dict(zip_sha256=sha(archive),qa_sha256=sha(qa),models={})
hit_lists={}
for key,dim in [("minilm",384),("bge_m3",1024)]:
    path=dest/(key+".pkl")
    assert sha(path)==raw["models"][key]["sha256"]
    with path.open("rb") as f: idx=pickle.load(f)
    assert idx["doc_ids"]==list(by_id) and idx["chunks_sha256"]==fingerprint(chunks)==fingerprint(idx["documents"])
    vec=idx["embeddings"]
    norms=np.linalg.norm(vec,axis=1)
    assert vec.shape==(5439,dim) and np.isfinite(vec).all() and np.allclose(norms,1,atol=1e-5)
    rankings=read(key+"_dev_top10.json")
    assert [r["id"] for r in rankings]==[q.id for q in records]
    pairs={}
    flags=[]
    for q,r in zip(records,rankings):
        hits=r["hits"]
        assert len(hits)==len(set(h[0] for h in hits))==10
        assert all(math.isfinite(score) for _,score in hits)
        assert all(hits[i][1]>=hits[i+1][1] for i in range(9))
        pairs[q.question]=[(cid,score,by_id[cid]) for cid,score in hits]
        flags.append(any(is_relevant(by_id[cid],q.relevant,"article") for cid,_ in hits[:5]))
    class Ranked:
        def search(self, query,k): return pairs[query][:k]
    metrics={}
    for level in ("article","clause"):
        report=evaluate_retrieval(records,Ranked(),k_values=[1,5],level=level,max_k=5)
        metrics[level]=report["metrics"]
    hit_lists[key]=flags
    summary["models"][key]=dict(shape=list(vec.shape),unique_chunk_ids=len(by_id),metrics=metrics,hit5_count=sum(flags),sha256=sha(path),min_l2=float(norms.min()),max_l2=float(norms.max()))
a,b=map(np.array,[hit_lists['minilm'],hit_lists['bge_m3']])
left,right=int((a & ~b).sum()),int((~a & b).sum())
n=left+right
summary["paired_hit5"]=dict(minilm_only=left,bge_only=right,mcnemar_p=min(1,2*sum(math.comb(n,i) for i in range(min(left,right)+1))/2**n))
(dest/"dev_retrieval_metrics.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
for key, data in summary["models"].items(): print(key,data["metrics"]["article"]["hit_rate_at_k"],data["metrics"]["article"]["mrr"],data["metrics"]["article"]["precision_at_k"],data["metrics"]["clause"]["hit_rate_at_k"])
print(summary["paired_hit5"])
