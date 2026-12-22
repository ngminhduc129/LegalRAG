"""Score completed blinded two-annotator human evaluation packets.

Computes:
  - Round 1 (retrieval sufficiency): exact agreement, Cohen's kappa, majority/adjudicated distribution.
  - Round 2 (answer correctness, completeness, clarity 1-5): quadratic-weighted Cohen's kappa, means,
    hallucination rate (unsupported_legal_claims / total_legal_claims), citation accuracy breakdown,
    and error taxonomy distribution.

Refuses to fabricate or fill blank cells: missing ratings are reported explicitly as incomplete.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


def read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cohen_kappa(a: Sequence[str], b: Sequence[str], weights: Optional[str] = None) -> Optional[float]:
    if len(a) != len(b) or not a:
        return None
    labels = sorted(set(a) | set(b))
    if len(labels) <= 1:
        return 1.0
    n = len(a)
    idx = {lab: i for i, lab in enumerate(labels)}
    m = len(labels)
    mat = [[0.0] * m for _ in range(m)]
    for x, y in zip(a, b):
        mat[idx[x]][idx[y]] += 1.0
    row_sum = [sum(mat[i]) for i in range(m)]
    col_sum = [sum(mat[i][j] for i in range(m)) for j in range(m)]

    def w(i: int, j: int) -> float:
        if weights == "quadratic":
            return ((i - j) ** 2) / ((m - 1) ** 2)
        return 0.0 if i == j else 1.0

    obs = sum(w(i, j) * mat[i][j] for i in range(m) for j in range(m)) / n
    exp = sum(w(i, j) * row_sum[i] * col_sum[j] for i in range(m) for j in range(m)) / (n * n)
    if exp == 0:
        return None
    return round(1.0 - obs / exp, 4)


def score_round1(rows_a: List[Dict[str, str]], rows_b: List[Dict[str, str]]) -> Dict[str, object]:
    map_a = {r["query_id"]: (r.get("context_sufficiency") or "").strip().lower() for r in rows_a}
    map_b = {r["query_id"]: (r.get("context_sufficiency") or "").strip().lower() for r in rows_b}
    shared = sorted(q for q in set(map_a) & set(map_b) if map_a[q] and map_b[q])
    if not shared:
        return {"status": "incomplete", "paired_rated": 0}
    vals_a = [map_a[q] for q in shared]
    vals_b = [map_b[q] for q in shared]
    agree = sum(x == y for x, y in zip(vals_a, vals_b))
    return {
        "status": "complete" if len(shared) == len(map_a) else "partial",
        "paired_rated": len(shared),
        "exact_agreement": round(agree / len(shared), 4),
        "cohen_kappa": cohen_kappa(vals_a, vals_b),
        "dist_annotator_a": dict(Counter(vals_a)),
        "dist_annotator_b": dict(Counter(vals_b)),
        "disagreements": [
            {"query_id": q, "a": map_a[q], "b": map_b[q]}
            for q in shared if map_a[q] != map_b[q]
        ],
    }


def _to_int(val: str) -> Optional[int]:
    s = (val or "").strip()
    if not s:
        return None
    return int(float(s))


def score_round2(rows_a: List[Dict[str, str]], rows_b: List[Dict[str, str]]) -> Dict[str, object]:
    ma = {r["query_id"]: r for r in rows_a}
    mb = {r["query_id"]: r for r in rows_b}
    shared = sorted(set(ma) & set(mb))
    out: Dict[str, object] = {"paired_items": len(shared), "scales": {}}

    for col in ("answer_correctness_1_5", "completeness_1_5", "clarity_1_5"):
        pairs = []
        for q in shared:
            va, vb = _to_int(ma[q].get(col, "")), _to_int(mb[q].get(col, ""))
            if va is not None and vb is not None:
                pairs.append((va, vb))
        if not pairs:
            out["scales"][col] = {"status": "incomplete", "n": 0}
            continue
        la = [str(x) for x, _ in pairs]
        lb = [str(y) for _, y in pairs]
        out["scales"][col] = {
            "status": "complete" if len(pairs) == len(shared) else "partial",
            "n": len(pairs),
            "mean_a": round(sum(x for x, _ in pairs) / len(pairs), 3),
            "mean_b": round(sum(y for _, y in pairs) / len(pairs), 3),
            "qwk_cohen_kappa": cohen_kappa(la, lb, weights="quadratic"),
        }

    halluc = {}
    citations = {}
    errors = {}
    for label, mapping in (("annotator_a", ma), ("annotator_b", mb)):
        tot_claims = unsup = 0
        c_ok = c_part = c_bad = 0
        err_cnt: Counter[str] = Counter()
        for q in shared:
            r = mapping[q]
            tc = _to_int(r.get("total_legal_claims", ""))
            uc = _to_int(r.get("unsupported_legal_claims", ""))
            if tc is not None and uc is not None:
                tot_claims += tc
                unsup += uc
            co = _to_int(r.get("citations_correct", ""))
            cp = _to_int(r.get("citations_partial", ""))
            cb = _to_int(r.get("citations_incorrect", ""))
            if co is not None:
                c_ok += co
            if cp is not None:
                c_part += cp
            if cb is not None:
                c_bad += cb
            ec = (r.get("primary_error_code") or "").strip().upper()
            if ec:
                err_cnt[ec] += 1
        halluc[label] = {
            "total_legal_claims": tot_claims,
            "unsupported_legal_claims": unsup,
            "hallucination_rate": round(unsup / tot_claims, 4) if tot_claims else None,
        }
        tot_cit = c_ok + c_part + c_bad
        citations[label] = {
            "correct": c_ok,
            "partial": c_part,
            "incorrect": c_bad,
            "accuracy": round(c_ok / tot_cit, 4) if tot_cit else None,
        }
        errors[label] = dict(err_cnt)

    out["hallucination"] = halluc
    out["citations"] = citations
    out["error_codes"] = errors
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--round1-a", type=Path)
    p.add_argument("--round1-b", type=Path)
    p.add_argument("--round2-a", type=Path)
    p.add_argument("--round2-b", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()

    result: Dict[str, object] = {}
    if args.round1_a and args.round1_b:
        result["round1"] = score_round1(read_csv(args.round1_a), read_csv(args.round1_b))
    if args.round2_a and args.round2_b:
        result["round2"] = score_round2(read_csv(args.round2_a), read_csv(args.round2_b))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
