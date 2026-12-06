"""Build a registry-wide Word corpus with part-local source coordinates."""

import hashlib
import json
import re
import shutil
from bisect import bisect_right
from pathlib import Path
from uuid import uuid4

from legal_rag.corpus.build import _git_commit
from legal_rag.corpus.registry import REPO_ROOT, load_registry
from legal_rag.corpus.word import _extract, chunk_paragraphs


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def _segments(row, layout, page_starts):
    text = row["text"]
    if not layout or row["paragraph"] != layout["paragraph"]:
        yield row, {}
        return
    if hashlib.sha256(text.encode()).hexdigest() != layout["paragraph_sha256"]:
        raise ValueError("Word paragraph differs from its verified layout")
    offsets = [0, *layout["line_starts"], len(text)]
    if offsets != sorted(set(offsets)):
        raise ValueError("Invalid Word paragraph offsets")
    for start, end in zip(offsets, offsets[1:]):
        segment = dict(row, text=text[start:end].strip())
        segment["page_start"] = bisect_right(page_starts, row["story_start"] + start)
        segment["page_end"] = bisect_right(page_starts, row["story_start"] + end - 1)
        yield segment, {"char_start": start, "char_end": end}


def build_word_registry(chunks_dir, run_id, document_ids=None, layout_cache=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", run_id):
        raise ValueError("Invalid run ID")
    if chunks_dir.resolve().is_relative_to(REPO_ROOT / "data/raw"):
        raise ValueError("Choose a chunks directory outside data/raw")
    target = chunks_dir / run_id
    if target.exists():
        raise FileExistsError(target)
    docs = load_registry().select(document_ids)
    if not docs or set(document_ids or []) - {d.document_id for d in docs}:
        raise ValueError("Unknown or excluded document ID")
    chunks_dir.mkdir(parents=True, exist_ok=True)
    manifest = dict(run_id=run_id, source_format="docx", strategy="legal_aware",
                    git_commit=_git_commit(), documents={}, page_basis="Word physical pages concatenated in registry part order")
    tmp = chunks_dir / f".word-{uuid4().hex}"
    tmp.mkdir()
    try:
        stage = Path(tmp) / "result"
        stage.mkdir()
        (stage / "by_document").mkdir()
        with (stage / "all_legal_aware.jsonl").open("x", encoding="utf-8") as combined:
            for doc in docs:
                inputs, paragraphs, locations = [], [], {}
                pages = 0
                layout = json.loads(doc.docx_layout.read_text(encoding="utf-8")) if doc.docx_layout else None
                if not doc.docx:
                    raise ValueError(f"{doc.document_id}: no registered DOCX")
                for part, path in enumerate(doc.docx, 1):
                    sha = _digest(path)
                    cache = layout_cache / f"{sha}.json" if layout_cache else None
                    if cache and cache.is_file():
                        ext = json.loads(cache.read_text(encoding="utf-8-sig"))
                    else:
                        copy = Path(tmp) / "input.docx"
                        shutil.copyfile(path, copy)
                        ext = _extract(copy, Path(tmp) / "paragraphs.json")
                    if layout and sha != layout["source_sha256"]:
                        raise ValueError(f"{path}: layout checksum mismatch")
                    inputs.append(dict(file=path.name, sha256=sha, pages=ext["page_count"],
                                       word_version=ext["word_version"], word_build=ext["word_build"]))
                    for row in ext["paragraphs"]:
                        for segment, chars in _segments(row, layout, ext.get("page_starts", [])):
                            n = len(paragraphs) + 1
                            locations[n] = dict(part=part, file=path.name, paragraph=row["paragraph"],
                                                first=segment["page_start"], last=segment["page_end"], **chars)
                            paragraphs.append(dict(segment, paragraph=n, page_start=pages+segment["page_start"],
                                                   page_end=pages+segment["page_end"]))
                    pages += ext["page_count"]
                rows, parsed = chunk_paragraphs(dict(paragraphs=paragraphs, page_count=pages), doc)
                with (stage / "by_document" / f"{doc.document_id}.jsonl").open("x", encoding="utf-8") as handle:
                    for row in rows:
                        for bound in ("start", "end"):
                            loc = locations[row[f"paragraph_{bound}"]]
                            row[f"word_{bound}"] = dict(file=loc["file"], part=loc["part"], paragraph=loc["paragraph"],
                                                        page=loc["first" if bound=="start" else "last"])
                            if f"char_{bound}" in loc:
                                row[f"word_{bound}"]["char_offset"] = loc[f"char_{bound}"]
                            row[f"paragraph_{bound}"] = loc["paragraph"]
                        row.update(
                            source_file=row["word_start"]["file"],
                            source_sha256=inputs[row["word_start"]["part"] - 1]["sha256"],
                            strategy="legal_aware",
                            run_id=run_id,
                        )
                        line = json.dumps(row, ensure_ascii=False) + "\n"
                        handle.write(line)
                        combined.write(line)
                manifest["documents"][doc.document_id] = dict(parts=inputs, chunks=len(rows), eligible=sum(c["retrieval_eligible"] for c in rows), articles=sorted(parsed.articles_seen),
                    missing_articles=sorted(parsed.missing_articles), parser_warnings=parsed.warnings,
                    layout_sha256=_digest(doc.docx_layout) if layout else None)
        manifest["chunks_sha256"] = _digest(stage / "all_legal_aware.jsonl")
        _save(stage / "run_manifest.json", manifest)
        _save(stage / "metrics.json", dict(documents=len(docs), chunks=sum(d["chunks"] for d in manifest["documents"].values()), retrieval_eligible=sum(d["eligible"] for d in manifest["documents"].values())))
        stage.rename(target)
    finally:
        shutil.rmtree(tmp)
    return target
