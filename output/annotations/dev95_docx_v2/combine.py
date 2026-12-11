"""Combine four locked rating exports. Run locally using Python 3."""
import argparse
import json
from collections import Counter
from pathlib import Path

FIELDS = {
    "evidence": ("Đủ","Một phần","Thiếu"),
    "correct": ("Đúng","Có ý sai","Sai toàn bộ","Không có trả lời nội dung","Chưa thể xác định"),
    "full": ("Đủ ý","Một phần","Thiếu toàn bộ","Chưa thể xác định"),
    "cause": ("Không thấy lỗi","Retrieval","Chunking","Qwen","Bộ lọc sau Qwen","Nhiều khâu","Chưa đủ bằng chứng"),
}
FIELDS.update(screenCorrect=FIELDS["correct"], screenFull=FIELDS["full"])


def agreement(a,b):
    n=len(a)
    observed=sum(x==y for x,y in zip(a,b,strict=True))/n
    ca,cb=Counter(a),Counter(b)
    chance=sum(v*cb[k] for k,v in ca.items())/n**2
    return dict(n=n,matches=round(observed*n),agreement=observed,
                cohen_kappa=(observed-chance)/(1-chance) if chance<1 else None)


def combine(manifest, exports):
    ids=list(manifest["mapping"])
    assert len(ids)==95
    forms={}
    for x in exports:
        key=(x["person"],x["stage"])
        if key in forms or key[0] not in ("A","B") or key[1] not in (1,2) or x.get("final") is not True or x["batch"]!=manifest["batch"] or set(x["rows"])!=set(ids):
            raise ValueError("Missing, duplicate, unsealed or incompatible form")
        for row in x["rows"].values():
            fields=["evidence"] if key[1]==1 else list(FIELDS)[1:]
            if any(row.get(k) not in FIELDS[k] for k in fields):
                raise ValueError("Missing rating")
            required=(["expected","basis"]+([] if row["evidence"]=="Đủ" else ["missing"])) if key[1]==1 else ["benchmark","why"]
            if any(not row.get(k,"").strip() for k in required) or (key[1]==2 and row.get("locked") is not True):
                raise ValueError("Missing explanation or reference")
        forms[key]=x
    for person in ("A","B"):
        if forms[person,2]["prior"]!=forms[person,1]:
            raise ValueError("Round 1 changed after sealing")
    cases=[]
    for id in ids:
        pair={p:{**forms[p,1]["rows"][id],**forms[p,2]["rows"][id]} for p in ("A","B")}
        differences=[k for k in FIELDS if pair["A"][k]!=pair["B"][k]]
        cases.append(dict(id=id,query_id=manifest["mapping"][id],ratings=pair,disagreements=differences,
                          adjudicated={k:None if k in differences else pair["A"][k] for k in FIELDS},
                          adjudication_note=""))
    summary={k:agreement([r["ratings"]["A"][k] for r in cases],[r["ratings"]["B"][k] for r in cases]) for k in FIELDS}
    return dict(batch=manifest["batch"],agreement_before_adjudication=summary,
                disagreements=sum(bool(r["disagreements"]) for r in cases),cases=cases)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest",type=Path)
    cli.add_argument("exports",nargs=4,type=Path)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    def read(path): return json.loads(path.read_text(encoding="utf-8-sig"))
    result=combine(read(args.manifest),[read(p) for p in args.exports])
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(result,file,ensure_ascii=False,indent=2)
    print(json.dumps(result["agreement_before_adjudication"],ensure_ascii=False,indent=2))
