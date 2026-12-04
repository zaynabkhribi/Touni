"""Step 2b (Preprocessing): clean the extracted text."""
import re
import unicodedata
from collections import Counter

PAGE_NUMBER_LINE = re.compile(r"(page\s*)?\d{1,3}(\s*/\s*\d{1,3})?", re.IGNORECASE)
# A line break inside a sentence: the previous line has no final punctuation
# and the next line starts with a lowercase letter.
MID_SENTENCE_BREAK = re.compile(r"(?<![.!?:;])\n(?=[a-zàâçéèêëîïôûùüÿœ])")


def _normalize_line(line: str) -> str:
    """Digits become '#', so 'Page 3' and 'Page 4' count as the same repeated line."""
    return re.sub(r"\d+", "#", line.strip().lower())


def find_repeated_lines(pages: list[dict], min_pages: int = 4, ratio: float = 0.4) -> dict[str, list[str]]:
    """Find short lines repeated on many pages of the same file (headers, footers, URLs)."""
    repeated = {}
    for source in {p["source"] for p in pages}:
        doc_pages = [p for p in pages if p["source"] == source]
        if len(doc_pages) < min_pages:
            continue
        counter = Counter()
        for p in doc_pages:
            seen = {_normalize_line(ln) for ln in p["text"].splitlines() if ln.strip()}
            counter.update(seen)
        threshold = max(2, int(ratio * len(doc_pages)))
        lines = [ln for ln, n in counter.items() if n >= threshold and len(ln) <= 80]
        if lines:
            repeated[source] = lines
    return repeated


def clean_text(text: str) -> str:
    """Clean one page of text."""
    text = unicodedata.normalize("NFKC", text)  # ligatures, odd spaces
    text = text.replace("­", "").replace("​", "")  # soft hyphen, zero-width space
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # words split with a hyphen at the end of a line
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if not PAGE_NUMBER_LINE.fullmatch(ln)]  # lone page numbers
    text = "\n".join(lines)
    text = MID_SENTENCE_BREAK.sub(" ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def preprocess_pages(pages: list[dict]) -> list[dict]:
    """Remove repeated headers and footers, clean every page, drop pages left empty."""
    repeated = find_repeated_lines(pages)
    cleaned = []
    for p in pages:
        to_remove = set(repeated.get(p["source"], []))
        kept = [ln for ln in p["text"].splitlines() if _normalize_line(ln) not in to_remove]
        text = clean_text("\n".join(kept))
        if text:
            cleaned.append({**p, "text": text})
    return cleaned