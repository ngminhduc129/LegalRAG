"""Recover visible legal labels at the left edge of Tesseract lines."""

import re
import unicodedata
from difflib import SequenceMatcher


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


def _is_title(line: str) -> bool:
    letters = [c for c in line if c.isalpha()]
    return len(letters) >= 5 and sum(c.isupper() for c in letters) >= 0.8 * len(letters)


def needs_layout_pass(lines: list[str]) -> bool:
    """Look for a display title near the start of an article."""
    return any(
        _is_title(line) and any(re.match(r"\W*Đi[ềê]u\s*\d+", s, re.I)
                                for s in lines[i + 1:i + 9])
        for i, line in enumerate(lines)
    )


def _display_label(line: str) -> str | None:
    # Require an isolated label. A prose reference must never seed an insertion.
    if re.search(r"\bmức", line, re.I):
        return None
    line = _fold(line).strip()
    match = re.fullmatch(r"[\W_]*(muc|mue|muce|muue|chuong)[\W_]*"
                         r"(\d+[a-z]?|[ivxlcdm]+)(?:[\W_]|[iñ])*", line)
    if match:
        word, number = match.groups()
        if word == "chuong" and (number.isdigit() or number.isalpha()):
            return "Chương " + number.upper()
        if word != "chuong" and number[0].isdigit():
            return "Mục " + number
    return None


def _title_key(line: str) -> str:
    return "".join(c for c in _fold(line) if c.isalnum())


def merge_layout_labels(lines: list[str], layout: list[str]) -> list[str]:
    """Transfer isolated labels only where the adjacent printed titles agree."""
    titles = {i: _title_key(s) for i, s in enumerate(lines) if _is_title(s)}
    replacements = {}
    for i in titles:
        if i:
            primary_label = _display_label(lines[i - 1])
            if primary_label:
                replacements[i - 1] = primary_label
    insertions = {}
    for j, candidate in enumerate(layout[:-1]):
        label = _display_label(candidate)
        if not label or not _is_title(layout[j + 1]):
            continue
        key = _title_key(layout[j + 1])
        context = _title_key(" ".join(layout[j + 2:j + 4]))
        scores = []
        for i, title in titles.items():
            similarity = SequenceMatcher(None, key, title).ratio()
            if similarity >= 0.75:
                nearby = _title_key(" ".join(lines[i + 1:i + 3]))
                scores.append((similarity + 0.3 * SequenceMatcher(None, context, nearby).ratio(), i))
        scores.sort(reverse=True)
        if not scores or (len(scores) > 1 and scores[0][0] - scores[1][0] < 0.05):
            continue
        i = scores[0][1]
        previous = lines[i - 1] if i else ""
        if _display_label(previous) == label:
            replacements[i - 1] = label
        elif i - 1 in replacements or re.match(
            r"^(?:Mục\s+\d+|Chương\s+(?:[IVXLCDM]+|\d+))\b", previous, re.I
        ):
            continue
        elif i and len(previous) <= 24 and (
            re.fullmatch(r"[\W_]*(?:chương|mục|mụe)\s*[\w!?]{0,4}[\W_]*", previous, re.I)
            or not any(c.isalnum() for c in previous)
        ):
            replacements[i - 1] = label
        else:
            insertions[i] = label
    result = []
    for i, line in enumerate(lines):
        if i in insertions:
            result.append(insertions[i])
        result.append(replacements.get(i, line))
    return result
