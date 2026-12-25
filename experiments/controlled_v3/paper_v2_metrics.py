"""Controlled hint ablation and metadata-strict retrieval evaluation.

The 300 published test questions are historically exposed, not a clean holdout.
Variants share the same redacted body and differ only in the two prefix hints.
Metrics count matching structured metadata, not legal validity or answer quality.
"""
from __future__ import annotations

import copy
import math
import re
import unicodedata
from collections import defaultdict
from collections.abc import Mapping


VARIANT_NAMES = ("no_hint", "article_only", "instrument_only", "both")
HISTORICAL_OVERLAP_TEST_IDS = frozenset(f"gold_cross_{n:04d}" for n in range(386, 391))
_SINGLE = re.compile(
    r"^Theo\s+Điều\s+(?P<article>\d+[a-zđ]?)"
    r"(?:\s+Kho[aả]n\s+(?P<clause>\d+[a-zđ]?))?\s+c[uủ]a\s+"
    r"(?P<doc>[^,]+),\s*(?P<body>.*)$", re.I | re.S,
)
_CROSS = re.compile(
    r"^So\s+s[aá]nh\s+Điều\s+(?P<article1>\d+[a-zđ]?)\s+c[uủ]a\s+"
    r"(?P<doc1>.+?)\s+v[aà]\s+Điều\s+(?P<article2>\d+[a-zđ]?)\s+c[uủ]a\s+"
    r"(?P<doc2>[^:]+):\s*(?P<body>.*)$", re.I | re.S,
)
_ARTICLE_OR_CLAUSE = re.compile(
    r"\b(?:Điều|Dieu|Khoản|Khoan)\s+\d+[a-zđ]?\b", re.I,
)
# Match document identifiers with legislative suffixes, while not masking monetary
# quantities, years or dates. Corpus names and numbers are additionally masked.
_LEGAL_DOC_NUMBER = re.compile(
    r"(?<!\w)\d{1,5}\s*/\s*(?:\d{4}\s*/\s*)?"
    r"(?:N[ĐD]\s*-\s*CP|TT(?:\s*-\s*[A-ZĐ]+)+|Q[ĐD](?:\s*-\s*[A-ZĐ]+)+|"
    r"QH\d+|VBHN(?:\s*-\s*[A-ZĐ]+)+|BL[ĐD]TBXH|H[ĐD]TP|UBTVQH\d+)\b",
    re.I,
)
# Generic phrases are not instrument-name hints. Only known full names/numbers
# and unknown explicit numbered instrument citations are redacted.
_NUMBERED_INSTRUMENT = re.compile(
    r"\b(?:Nghị\s+định|Nghi\s+dinh|Thông\s+tư|Thong\s+tu|"
    r"Quyết\s+định|Quyet\s+dinh|Nghị\s+quyết|Nghi\s+quyet|Luật|Luat)"
    r"\s+(?:số\s+|so\s+)?\d{1,5}\s*/\s*(?:\d{4}\s*/\s*)?"
    r"[A-ZĐ][A-ZĐ0-9]*(?:\s*-\s*[A-ZĐ0-9]+)*\b", re.I,
)
_LABOR_ALIAS = re.compile(r"\b(?:BLLĐ|BLLD|Bo\s+luat\s+Lao\s+dong|Bộ\s+luật\s+Lao\s+động)"
                           r"(?:\s+năm\s+2019|\s+2019)?\b", re.I)


def _nfc(text):
    return unicodedata.normalize("NFC", str(text or ""))


def _fold(text):
    val = unicodedata.normalize("NFD", _nfc(text).casefold()).replace("đ", "d")
    return " ".join("".join(ch for ch in val if not unicodedata.combining(ch)).split())


def _number(value):
    """Normalize a field with its entire identifier (do not conflate 12 and 12a)."""
    if value is None:
        return None
    val = _nfc(value).strip()
    if val.casefold() in ("", "none", "null"):
        return None
    match = re.fullmatch(r"(?:(?:Điều|Dieu|Khoản|Khoan)\s+)?(\d+[a-zđ]?)", val, re.I)
    return match.group(1).casefold() if match else val.casefold()


def _doc_aliases(corpus):
    docs = defaultdict(set)
    rows = corpus.values() if isinstance(corpus, Mapping) else corpus
    for chunk in rows:
        if chunk.get("document_id"):
            for field in ("document_name", "document_number"):
                if chunk.get(field):
                    docs[chunk["document_id"]].add(_nfc(chunk[field]).strip())
    return docs


def _alias_pattern(names):
    # Exact full labels, with flexible spaces to tolerate OCR spacing variation.
    pats = [r"\s+".join(re.escape(word) for word in name.split())
            for name in sorted(names, key=lambda s: (-len(s), s)) if name]
    if not pats:
        return re.compile(r"(?!x)x")
    return re.compile(r"(?<!\w)(?:" + "|".join(pats) + r")(?!\w)", re.I)


def _mask_body(body, alias_rx):
    redactions = []

    def mask(pattern, label, text):
        def replace(match):
            redactions.append({"kind": label, "text": match.group(0)})
            return "[tham chiếu]" if label == "article_or_clause" else "[văn bản]"
        return pattern.sub(replace, text)

    # Longest named references first, then explicit identifiers that are not in
    # the paper corpus (e.g. Article 51's list of repealed decrees).
    body = mask(_LABOR_ALIAS, "instrument_name_or_number", body)
    body = mask(alias_rx, "instrument_name_or_number", body)
    body = mask(_NUMBERED_INSTRUMENT, "instrument_name_or_number", body)
    body = mask(_LEGAL_DOC_NUMBER, "instrument_name_or_number", body)
    body = mask(_ARTICLE_OR_CLAUSE, "article_or_clause", body)
    return body.strip(), redactions


def make_variants(qas, corpus):
    """Return four QA-like lists preserving ids, gold refs and a per-row audit.

    The original synthetic dataset supplies both hints within a template prefix.
    We extract rather than invent hints, verify against corpus metadata and gold
    tuples, strip clause hints from every arm, and mask additional explicit
    instrument/article identifiers within the body. Semantic vocabulary and
    substantive numbers are kept. The standardized both-condition is *not* the
    unchanged original; originals remain the regression set.

    Unsupported/mismatched rows are retained, marked eligible=False in all
    four arms, with no fabricated missing legal hints. The caller can report
    full-cohort and eligible-only sensitivity analyses.
    """
    aliases_by_doc = _doc_aliases(corpus)
    alias_rx = _alias_pattern({x for names in aliases_by_doc.values() for x in names})
    out = {name: [] for name in VARIANT_NAMES}
    seen_ids = set()
    for q in qas:
        qid = q["id"]
        if qid in seen_ids:
            raise ValueError(f"Duplicate question id: {qid}")
        seen_ids.add(qid)
        question = _nfc(q["question"]).strip()
        gold = q["relevant"]
        cross = _CROSS.fullmatch(question)
        single = _SINGLE.fullmatch(question)
        reasons = []
        removed_clause = None
        if cross:
            hints = [(cross.group("article1"), cross.group("doc1").strip()),
                     (cross.group("article2"), cross.group("doc2").strip())]
            raw_body = cross.group("body")
            kind = "cross_document"
        elif single:
            hints = [(single.group("article"), single.group("doc").strip())]
            raw_body = single.group("body")
            removed_clause = single.group("clause")
            kind = "single_document"
        else:
            hints = []
            raw_body = question
            kind = "unrecognized"
            reasons.append("unsupported_prefix")
        if len(hints) != len(gold):
            reasons.append("prefix_reference_count_mismatch")
        # Verify order-independent one-to-one assignment, retaining original
        # order of hints for cross-document prompts.
        remaining = list(gold)
        for article, document in hints:
            matched = next((i for i, ref in enumerate(remaining)
                            if _number(article) == _number(ref.get("article"))
                            and _fold(document) in {
                                _fold(alias) for alias in aliases_by_doc.get(ref["document_id"], ())
                            }), None)
            if matched is None:
                reasons.append(f"unmatched_original_hint:{article}|{document}")
            else:
                remaining.pop(matched)
        if removed_clause is not None and len(gold) == 1:
            if _number(removed_clause) != _number(gold[0].get("clause")):
                reasons.append("original_clause_gold_mismatch")

        body, redactions = _mask_body(raw_body, alias_rx)
        if not body:
            reasons.append("empty_body")
        residuals = []
        for rx in (_ARTICLE_OR_CLAUSE, alias_rx, _NUMBERED_INSTRUMENT, _LEGAL_DOC_NUMBER, _LABOR_ALIAS):
            residuals.extend(m.group(0) for m in rx.finditer(body))
        if residuals:
            reasons.append("explicit_lexical_hint_remains")
        if kind == "cross_document":
            base = "So sánh: " + body
        else:
            base = body
        audit = {
            "eligible": not reasons,
            "reasons": reasons,
            "template": kind,
            "original_question": question,
            "base_question": base,
            "removed_clause_prefix": removed_clause,
            "article_hints": [f"Điều {a}" for a, _ in hints],
            "instrument_hints": [d for _, d in hints],
            "body_redactions": redactions,
            "lexical_residual_hints": residuals,
            "historical_duplicate_test_id": qid in HISTORICAL_OVERLAP_TEST_IDS,
        }

        for variant in VARIANT_NAMES:
            articles = variant in ("article_only", "both")
            instruments = variant in ("instrument_only", "both")
            # Shared prefix format for nonempty treatments. For cross-document
            # both, pair article & instrument in their original order.
            parts = []
            if articles or instruments:
                for art, doc in hints:
                    item = []
                    if articles:
                        item.append(f"Điều {art}")
                    if instruments:
                        item.append(("của " if articles else "") + doc)
                    parts.append(" ".join(item))
            text = ("; ".join(parts) + " — " if parts else "") + base
            row = copy.deepcopy(q)
            row["question"] = text
            row["hint_variant"] = variant
            row["hint_audit"] = copy.deepcopy(audit)
            out[variant].append(row)
    return out


def audit_variants(variants):
    """Compact cohort audit from the no-hint arm, with all row audit flags saved."""
    rows = variants["no_hint"]
    audits = [row["hint_audit"] for row in rows]
    collision_summary = {}
    for variant, group in variants.items():
        by_text = defaultdict(list)
        for row in group:
            by_text[_fold(row["question"])].append(row["id"])
        collision_summary[variant] = {
            "unique_normalized_questions": len(by_text),
            "duplicate_id_groups": [qids for qids in by_text.values() if len(qids) > 1],
        }
    return {
        "n": len(rows),
        "eligible": sum(a["eligible"] for a in audits),
        "n_body_redactions": sum(bool(a["body_redactions"]) for a in audits),
        "n_clause_prefix_removed": sum(a["removed_clause_prefix"] is not None for a in audits),
        "ineligible_ids": [row["id"] for row in rows if not row["hint_audit"]["eligible"]],
        "historical_overlap_ids": sorted(row["id"] for row in rows
                                         if row["hint_audit"]["historical_duplicate_test_id"]),
        "n_semantic_hints_not_audited": len(rows),
        "normalized_text_collisions": collision_summary,
    }


def strict_match(ref, chunk):
    """True if *one* metadata source matches the exact gold doc/article/clause.

    Gold clause=None is article-level. For aggregated chunks, check each source
    ref as a whole tuple; never independently combine document/article/clause
    from different refs. Evidence IDs do not override contradictory structural
    metadata and, when provided, additionally require the explicit source ID.
    This matches structural metadata only; a truncated partial source may still
    lack the supporting words.
    """
    evidence_ids = set(ref.get("evidence_chunk_ids") or ())
    def matches(row, cid):
        if row.get("document_id") != ref.get("document_id"):
            return False
        required_art = _number(ref.get("article"))
        if required_art is None or _number(row.get("article")) != required_art:
            return False
        required_clause = _number(ref.get("clause"))
        if required_clause is not None and _number(row.get("clause")) != required_clause:
            return False
        return not evidence_ids or cid in evidence_ids
    sources = chunk.get("source_refs") or []
    if sources:
        return any(matches(src, src.get("source_chunk_id")) for src in sources)
    return matches(chunk, chunk.get("chunk_id"))


def evaluate(qas, rankings, by_id, *, ks=(1, 3, 5, 10, 20)):
    """Strict Hit@k, MRR@10, per-query reference recall and all-reference coverage.

    Missing qids, duplicate rankings or unknown chunk ids are configuration
    errors rather than silently counted misses. An explicitly empty ranking is
    a legitimate miss. Full-list metrics support variable context-budget arms.
    """
    qas = list(qas)
    ids = [q["id"] for q in qas]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate query IDs")
    if set(rankings) != set(ids):
        raise ValueError("Ranking and gold query ID sets differ")
    if not qas:
        raise ValueError("No QA rows")
    ks = tuple(sorted(set(ks) | {1, 5}))
    if any(k < 1 for k in ks):
        raise ValueError("All k must be positive")
    rows = []
    for q in qas:
        qid = q["id"]
        cids = list(rankings[qid])
        refs = q.get("relevant") or []
        if not refs:
            raise ValueError(f"No positive gold refs for {qid}")
        if len(cids) != len(set(cids)):
            raise ValueError(f"Duplicate ranked chunk IDs for {qid}")
        covered = [set(i for i, ref in enumerate(refs) if strict_match(ref, by_id[cid]))
                   for cid in cids]
        first = next((i + 1 for i, s in enumerate(covered) if s), None)
        def at(k):
            matched = set().union(*covered[:k])
            return bool(matched), len(matched) == len(refs), len(matched) / len(refs)
        row = {"query_id": qid, "first_relevant_rank": first, "n_ranked": len(cids),
               "n_gold_refs": len(refs), "mrr10": 1.0 / first if first and first <= 10 else 0.0}
        for k in ks:
            hit, all_refs, recall = at(k)
            row[f"hit{k}"] = hit
            row[f"all_refs{k}"] = all_refs
            row[f"recall{k}"] = recall
        hit, all_refs, recall = at(len(covered))
        row.update(hit_full=hit, all_refs_full=all_refs, recall_full=recall)
        rows.append(row)
    metrics = ["mrr10", "hit_full", "all_refs_full", "recall_full", "n_ranked"]
    for k in ks:
        metrics.extend([f"hit{k}", f"all_refs{k}", f"recall{k}"])
    def summarize(subset):
        n = len(subset)
        result = {key: sum(row[key] for row in subset) / n for key in metrics}
        result["n"] = n
        result["n_multi_reference"] = sum(row["n_gold_refs"] > 1 for row in subset)
        result["hit_at_k"] = {str(k): {"hits": sum(row[f"hit{k}"] for row in subset),
                                       "rate": result[f"hit{k}"]} for k in ks}
        result["mrr_at_10"] = result["mrr10"]
        return result
    n = len(rows)
    summary = summarize(rows)
    retained = [r for r in rows if r["query_id"] not in HISTORICAL_OVERLAP_TEST_IDS]
    if 0 < len(retained) < n:
        summary["historical_overlap_sensitivity"] = {
            "excluded_query_ids": sorted(set(ids).intersection(HISTORICAL_OVERLAP_TEST_IDS)),
            "note": "Historically exposed set with exact historical dev/test duplicates excluded; not a clean holdout.",
            "summary": summarize(retained),
        }
    return {"n": n, "summary": summary, "rows": rows, "hit_at_k": summary["hit_at_k"],
            "mrr_at_10": summary["mrr10"]}


def paired(before_rows, after_rows, key="hit5", *, seed=42, bootstrap_samples=20000, exclude_ids=()):
    """Paired exact McNemar and seeded percentile CI of after−before.

    Delta / CI are proportions, not pp. A comparison with no discordant pairs
    returns p=1. CI resamples entire paired outcomes, not arms separately.
    """
    import numpy as np
    def by_query(rows):
        result = {}
        for r in rows:
            if r["query_id"] in result:
                raise ValueError("Duplicate paired query ID")
            v = r[key]
            if v not in (True, False):
                raise ValueError(f"Paired McNemar requires binary metric {key}")
            result[r["query_id"]] = bool(v)
        return result
    before, after = by_query(before_rows), by_query(after_rows)
    if set(before) != set(after):
        raise ValueError("Paired comparisons require identical query IDs")
    excluded = set(exclude_ids)
    before = {qid: value for qid, value in before.items() if qid not in excluded}
    after = {qid: value for qid, value in after.items() if qid not in excluded}
    if not before:
        raise ValueError("Paired comparisons require identical nonempty query IDs")
    gains = sum(not v and after[qid] for qid, v in before.items())
    losses = sum(v and not after[qid] for qid, v in before.items())
    both_true = sum(v and after[qid] for qid, v in before.items())
    n = len(before)
    both_false = n - gains - losses - both_true
    discordant = gains + losses
    p_value = (min(1.0, 2 * sum(math.comb(discordant, k)
                                for k in range(min(gains, losses) + 1)) / 2**discordant)
               if discordant else 1.0)
    if bootstrap_samples < 1:
        raise ValueError("bootstrap_samples must be positive")
    rng = np.random.default_rng(seed)
    boot = rng.multinomial(n, [losses/n, (n-discordant)/n, gains/n], size=bootstrap_samples)
    ci = np.quantile((boot[:, 2] - boot[:, 0]) / n, [0.025, 0.975])
    return {"metric": key, "n": n, "gain": int(gains), "loss": int(losses),
            "both_true": int(both_true), "both_false": int(both_false),
            "before": sum(before.values())/n, "after": sum(after.values())/n,
            "delta": (gains-losses)/n, "ci95": ci.tolist(), "p_value": p_value,
            "bootstrap_samples": bootstrap_samples, "seed": seed,
            "excluded_ids": sorted(excluded)}


def holm(pvalues):
    """Holm–Bonferroni adjusted p-values across one predeclared family."""
    ordered = sorted(pvalues.items(), key=lambda kv: (kv[1], str(kv[0])))
    adjusted = {}
    running = 0.0
    for i, (name, p) in enumerate(ordered):
        if not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("Invalid p-value")
        running = min(1.0, max(running, p * (len(ordered) - i)))
        adjusted[name] = running
    return {name: adjusted[name] for name in pvalues}
