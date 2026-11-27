import pytest

from legal_rag.corpus.ocr import LegalLabelTesseractEngine, TesseractEngine, _config_params
from legal_rag.corpus.ocr_labels import recover_label


@pytest.mark.parametrize(("source", "expected"), [
    ("; Chương III", "Chương III"),
    ("„ Mục 2", "Mục 2"),
    ("_ Điêu 12. Quy định", "Điều 12. Quy định"),
    ("„ 1. Nội dung", "1. Nội dung"),
    ("_. ©) Nội dung", "c) Nội dung"),
    ("a)Nội dung", "a) Nội dung"),
    ("Căn cứ Điều 5 của Luật", "Căn cứ Điều 5 của Luật"),
    ("Điều 35 của Luật", "Điều 35 của Luật"),
    ("Mức 1: 13.000 đồng", "Mức 1: 13.000 đồng"),
    ("1.5 triệu đồng", "1.5 triệu đồng"),
    ("Chương VU", "Chương VU"),
    ("." * 900, "." * 900),
])
def test_recover_label(source, expected):
    assert recover_label(source) == expected
    assert recover_label(expected) == expected


def test_legal_engine_uses_recovery_and_separate_cache(monkeypatch):
    monkeypatch.setattr(TesseractEngine, "__post_init__", lambda self: None)
    monkeypatch.setattr(TesseractEngine, "ocr_image", lambda self, image: ["„ 1. Nội dung"])
    engine = LegalLabelTesseractEngine()
    assert engine.ocr_image(b"image") == ["1. Nội dung"]
    assert _config_params(engine, 300) != _config_params(TesseractEngine(), 300)
