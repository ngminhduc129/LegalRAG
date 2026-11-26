"""Build legal-aware chunks from Word's main text story without rasterization."""

import hashlib
import json
import re
import shutil
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from legal_rag.chunking.legal_aware import LegalAwareChunker
from legal_rag.corpus.build import _git_commit, validate_chunk_id_invariant
from legal_rag.corpus.registry import DocumentMeta
from legal_rag.parsing.parser import parse_legal_structure


def _extract(source: Path, destination: Path) -> dict:
    powershell = shutil.which("powershell.exe")
    if not powershell:
        raise RuntimeError("DOCX pagination requires Windows and Microsoft Word desktop.")
    script = Path(__file__).with_name("read_word.ps1")
    result = subprocess.run(
        [powershell, "-NoProfile", "-NonInteractive", "-File", str(script),
         "-Source", str(source.resolve()), "-OutputPath", str(destination.resolve())],
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip()
        raise RuntimeError(f"Word extraction failed: {detail}")
    return json.loads(destination.read_text(encoding="utf-8-sig"))


def chunk_paragraphs(extraction: dict, document: DocumentMeta):
    paragraphs = extraction["paragraphs"]
    locations = {}
    lines = []
    for row in paragraphs:
        ordinal = row["paragraph"]
        if ordinal in locations or not 1 <= row["page_start"] <= row["page_end"] <= extraction["page_count"]:
            raise ValueError(f"Invalid Word source location at paragraph {ordinal}")
        locations[ordinal] = row
        text = row["text"]
        if row.get("list_label"):
            text = row["list_label"] + " " + text
        for line in text.splitlines():
            line = unicodedata.normalize("NFC", line).strip()
            if line:
                # The parser aggregates min/max source coordinates. Use the Word
                # paragraph ordinal internally, then resolve both physical pages below.
                lines.append({"text": line, "page": ordinal, "text_source": "docx"})

    parsed = parse_legal_structure(lines, document)
    chunks = LegalAwareChunker(document).chunk(parsed.chunks)
    if not chunks or not any(c.get("article") or c["chunk_type"] == "appendix" for c in chunks):
        raise ValueError("No legal articles or appendices recognized in the Word body.")
    for chunk in chunks:
        first = locations[chunk["page_start"]]
        last = locations[chunk["page_end"]]
        chunk.update(
            source_format="docx", paragraph_start=first["paragraph"], paragraph_end=last["paragraph"],
            page_start=first["page_start"], page_end=last["page_end"],
            retrieval_eligible=chunk["chunk_type"] != "appendix",
        )
    if validate_chunk_id_invariant(chunks, "legal_aware", document.document_id):
        raise ValueError("Chunk IDs differ from their legal structure metadata")
    if len({chunk["chunk_id"] for chunk in chunks}) != len(chunks):
        raise ValueError("Duplicate chunk IDs in Word output")
    return chunks, parsed


def build_word(source: Path, document: DocumentMeta, chunks_dir: Path, run_id: str) -> Path:
    if source.suffix.lower() != ".docx" or not source.is_file():
        raise ValueError("Supply an existing .docx file")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", run_id):
        raise ValueError("Invalid run ID")
    target = chunks_dir / run_id
    if chunks_dir.resolve().is_relative_to((Path(__file__).resolve().parents[3] / "data/raw").resolve()):
        raise ValueError("Choose a chunks directory outside data/raw")
    if target.exists():
        raise FileExistsError(f"Run already exists: {target}")
    chunks_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=chunks_dir) as work:
        work = Path(work)
        # Word can create owner files next to an open document. Work on a
        # byte-identical private copy so the raw corpus remains read-only.
        copy = work / "input.docx"
        shutil.copyfile(source, copy)
        digest = hashlib.sha256(copy.read_bytes()).hexdigest()
        stage = work / "result"
        stage.mkdir()
        extraction = _extract(copy, stage / "paragraphs.json")
        chunks, parsed = chunk_paragraphs(extraction, document)
        with (stage / "all_legal_aware.jsonl").open("x", encoding="utf-8") as handle:
            for chunk in chunks:
                chunk.update(source_file=source.name, source_sha256=digest)
                handle.write(json.dumps(chunk, ensure_ascii=False) + "\n")
        manifest = {
            "run_id": run_id, "git_commit": _git_commit(), "source": str(source.resolve()),
            "source_sha256": digest, "document": document.as_metadata(), "strategy": "legal_aware",
            "extraction": "Word main story including tables, direct text and rendered list labels",
            "page_basis": "Physical pages after Word repagination; paragraph ranges are 1-based",
            "ocr": False, "word_version": extraction["word_version"], "word_build": extraction["word_build"],
            "profile": document.profile, "expected_articles": document.expected_articles,
            "parser_coordinate": "Paragraph ordinals in parser diagnostics",
            "parser_warnings": parsed.warnings,
        }
        metrics = {
            "pages": extraction["page_count"], "nonempty_paragraphs": len(extraction["paragraphs"]),
            "chunks": len(chunks), "articles_seen": sorted(parsed.articles_seen),
            "missing_articles": sorted(parsed.missing_articles),
            "chunk_types": dict(Counter(c["chunk_type"] for c in chunks)),
        }
        for name, data in [("run_manifest.json", manifest), ("metrics.json", metrics)]:
            (stage / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        stage.rename(target)
    return target
