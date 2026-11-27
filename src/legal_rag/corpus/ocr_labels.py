"""Recover visible legal labels at the left edge of Tesseract lines."""

import re
import unicodedata


# Isolated specks can precede centered headings or left-aligned list markers.
# Never discard digits, or a prose prefix such as "theo" or "tại".
_SPECKS = r"""[\s|\\_„“”"'.,;:~]+"""
_HEADING = re.compile(
    r"""^(?:[\s|\\_„“”"'.,;:~=\-]|(?:[Ñì]|ii|mm)(?=\s))*"""
    r"(?P<word>[^\W\d_]+)\s+(?P<number>[0-9]+[a-zđ]?|[IVXLCDM]+)\b",
    re.IGNORECASE,
)
_LIST = re.compile(
    rf"^(?:{_SPECKS})?(?P<marker>(?:[0-9]+[a-zđ]?\s*\.|[a-zđ©]\s*\)))"
    r"(?P<gap>\s*)(?P<body>[^\W\d_].*)$", re.IGNORECASE,
)


def _fold(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word.casefold())
                   if not unicodedata.combining(c)).replace("đ", "d")


def recover_label(line: str) -> str:
    """Keep the observed numeral and body; never fill a gap by counting."""
    match = _HEADING.match(line)
    if match:
        word, number = match.group("word", "number")
        label = {"chuong": "Chương", "muc": "Mục", "dieu": "Điều"}.get(_fold(word))
        tail = line[match.end():]
        if label == "Chương" and re.fullmatch(r"[IVXLCDM]+|\d+", number):
            return f"{label} {number}{tail}"
        if label == "Mục" and number[0].isdigit() and word.casefold() != "mức":
            return f"{label} {number}{tail}"
        if label == "Điều" and number[0].isdigit():
            # Require the heading delimiter; bare cross-references are common.
            title = re.match(r"^\s*\.\s*(.*)$", tail)
            if title:
                return f"{label} {number}. {title[1]}".rstrip()
    match = _LIST.match(line)
    if match:
        marker = "".join(match["marker"].split()).replace("©", "c")
        return f"{marker} {match['body']}"
    return line
