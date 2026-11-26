"""Regression tests for Word provenance, hierarchy and run isolation."""

import json

import pytest

from legal_rag.corpus import word
from legal_rag.corpus.registry import DocumentMeta


def test_word_build_preserves_locators_lists_and_input(tmp_path, monkeypatch):
    source = tmp_path / "source.docx"
    source.write_bytes(b"test input")
    document = DocumentMeta("word_edition", "Test", "TEST")
    rows = [
        (2, "Điều 1. Thời giờ làm việc", "", 1, 1),
        (4, "Người lao động có quyền:", "1.", 1, 1),
        (5, "Nghỉ hằng năm.", "a)", 1, 2),
        (7, "Nghỉ lễ.", "b)", 2, 2),
    ]

    def extract(copy, destination):
        assert copy != source and copy.read_bytes() == source.read_bytes()
        payload = {
            "word_version": "fixture", "word_build": "fixture", "page_count": 2,
            "paragraphs": [dict(paragraph=n, text=t, list_label=l, page_start=s, page_end=e)
                           for n, t, l, s, e in rows],
        }
        destination.write_text(json.dumps(payload), encoding="utf-8")
        return payload

    monkeypatch.setattr(word, "_extract", extract)
    root = tmp_path / "runs"
    run = word.build_word(source, document, root, "first")
    chunks = [json.loads(line) for line in (run / "all_legal_aware.jsonl").read_text(encoding="utf-8").splitlines()]
    point = next(c for c in chunks if c.get("point") == "a")
    assert (point["article"], point["clause"]) == ("Điều 1", "1")
    assert (point["paragraph_start"], point["paragraph_end"]) == (5, 5)
    assert (point["page_start"], point["page_end"]) == (1, 2)
    assert point["source_file"] == source.name and point["document_id"] == document.document_id
    assert point["parent_id"] in {c["chunk_id"] for c in chunks}
    with pytest.raises(FileExistsError):
        word.build_word(source, document, root, "first")
    with pytest.raises(ValueError):
        word.build_word(source, document, root, "../first")
    assert source.read_bytes() == b"test input"


def test_failed_extraction_does_not_publish_partial_run(tmp_path, monkeypatch):
    def fail(source, destination):
        raise RuntimeError("Word unavailable")

    monkeypatch.setattr(word, "_extract", fail)
    source = tmp_path / "source.docx"
    source.touch()
    with pytest.raises(RuntimeError, match="Word unavailable"):
        word.build_word(source, DocumentMeta("d", "Test", "TEST"), tmp_path / "runs", "r")
    assert list((tmp_path / "runs").iterdir()) == []
