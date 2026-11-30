import pytest

from legal_rag.corpus.ocr import LegalLabelTesseractEngine, TesseractEngine, _config_params
from legal_rag.corpus.ocr_labels import merge_layout_labels, needs_layout_pass, recover_label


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


def test_layout_heading_requires_a_matching_title_and_preserves_body():
    primary = ["Câu trước.", "QUY ĐỊNH CHUNG", "Điều 5. Phạm vi"]
    assert needs_layout_pass(primary)
    for prefix in ("Mục 2 Chương IV của Luật", "Mức 2", "Mục ?"):
        assert merge_layout_labels(primary, [prefix, *primary[1:]]) == primary
    assert merge_layout_labels(primary, ["Mục 2", "HIỆU LỰC THI HÀNH"]) == primary
    assert merge_layout_labels(primary, ["Mục 2", *primary[1:]]) == [
        primary[0], "Mục 2", *primary[1:]
    ]


def test_layout_repairs_unreadable_ancestor_and_leaves_conflicting_numbers():
    assert merge_layout_labels(["Chương JI", "QUY ĐỊNH CHUNG"],
                               ["Chương II", "QUY ĐỊNH CHUNG"])[0] == "Chương II"
    primary = ["Mục 2", "QUY ĐỊNH CHUNG"]
    assert merge_layout_labels(primary, ["Mục 1", primary[1]]) == primary
    assert merge_layout_labels(["_— „ Mụe3", primary[1]], ["Mục 5", primary[1]]) == [
        "Mục 3", primary[1]
    ]
