"""Build offline, two-stage Vietnamese LegalRAG rating forms from a frozen dev run."""
import argparse
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root, run, dest):
    corpus = root / "data/chunks/docx_legal_v1/all_legal_aware.jsonl"
    questions = root / "data/qa/dev_no_article_numbers_20261203.jsonl"
    pred_path = run / "dev/dev_predictions.jsonl"
    aud_path = run / "dev/dev_citation_audit.jsonl"
    ranking_path = run / "retrieval.json"
    lock = load(run / "lock.json")
    assert digest(corpus) == lock["files"]["corpus.jsonl"] and digest(questions) == lock["files"]["dev.jsonl"]
    dev, predictions, audits = rows(questions), rows(pred_path), rows(aud_path)
    assert len(dev) == 95 == len({q["id"] for q in dev}) and all(q["split"] == "dev" for q in dev)
    ranking = load(ranking_path)
    ordered = [q["id"] for q in dev]
    assert ordered == ranking["ids"][:95]
    all_chunks = rows(corpus)
    corpus_by_id = {c["chunk_id"]: c for c in all_chunks}
    artifacts = {p.name: digest(p) for p in [questions, corpus, pred_path, aud_path, ranking_path]}
    batch = hashlib.sha256(json.dumps(artifacts, sort_keys=True).encode()).hexdigest()[:16]
    cache = {}
    blind, review = {}, {}
    for i, (q, pred, aud) in enumerate(zip(dev, predictions, audits, strict=True)):
        assert q["id"] == pred["query_id"] == aud["query_id"] and q["question"] == pred["question"]
        ids = pred["chunk_ids"]
        assert len(set(ids)) == 5 and ids == ranking["rankings"]["bge"][i][:5]
        code = f"D{i+1:03}"
        sources = []
        for cid in ids:
            c = corpus_by_id[cid]
            fields = [c[k] for k in ("document_id","document_name","document_number","article","article_title") if c.get(k)]
            if c.get("clause"): fields.append("Khoản " + str(c["clause"]))
            if c.get("point"): fields.append("Điểm " + str(c["point"]))
            status = c.get("status", "unknown")
            if c.get("effective_from"): status += "; bắt đầu có hiệu lực: " + str(c["effective_from"])
            fields.append("Hiệu lực: " + status)
            sources.append({"title": " · ".join(fields), "text": c["content"]})
        blind[code] = {"question": q["question"], "sources": sources}
        references = []
        candidates = {}
        for ref in q["relevant"]:
            doc, article = ref["document_id"], "Điều " + str(ref["article"])
            article_chunks = [c for c in all_chunks if c["document_id"] == doc and c.get("article") == article]
            for chunk in article_chunks:
                if chunk.get("retrieval_eligible", True):
                    candidates[chunk["chunk_id"]] = chunk["content"]
            for part in sorted({c["source_sha256"] for c in article_chunks}):
                selected = [c for c in article_chunks if c["source_sha256"] == part]
                if part not in cache:
                    cache[part] = load(root / "output/docx_layout_migration_20261207" / (part+".json"))["paragraphs"]
                locs = [c[k]["paragraph"] for c in selected for k in ("word_start","word_end") if c.get(k) and c[k]["file"] == c["source_file"]]
                if not locs: continue
                paras = [f"¶{p['paragraph']}  {p.get('list_label') or ''} {p['text']}" for p in cache[part] if min(locs)-1 <= p["paragraph"] <= max(locs)]
                references.append({"title": f"{selected[0]['source_file']} · {article} · Khoản gợi ý {ref.get('clause') or '—'}", "text":"\n".join(paras)})
        review[code] = {**blind[code], "raw":pred["raw_model_output"], "outcome":pred["outcome"],
                        "final":aud["screened_answer"], "refs":references, "chunk_ids":ids, "candidates":candidates}
    manifest = {"batch":batch,"inputs":artifacts,"mapping":dict(zip(blind,ordered,strict=True))}
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    template = (HERE/"form.html").read_text(encoding="utf-8")
    for person,seed in [("A",31),("B",73)]:
        order=list(blind)
        random.Random(seed).shuffle(order)
        for stage,data,folder in [(1,blind,"01_phat_truoc"),(2,review,"02_dieu_phoi_giu")]:
            path = dest/folder/f"nguoi_{person}.html"
            path.parent.mkdir(exist_ok=True)
            payload = dict(batch=batch,person=person,stage=stage,order=order,items=data)
            html=template.replace("/*PAYLOAD*/null",json.dumps(payload,ensure_ascii=False).replace("<","\\u003c"))
            path.write_text(html,encoding="utf-8")
    for name in ("HUONG_DAN.md","combine.py"):
        (dest/name).write_bytes((HERE/name).read_bytes())


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run",type=Path)
    cli.add_argument("dest",type=Path)
    cli.add_argument("--root",type=Path,default=ROOT)
    opt=cli.parse_args()
    build(opt.root,opt.run,opt.dest)

