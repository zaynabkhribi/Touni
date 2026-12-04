"""Step 1 (Loading) and step 2a (Parsing): read the PDFs page by page with PyMuPDF."""
from pathlib import Path

import fitz  # PyMuPDF

from src.config import RAW_DIR, SORT_TEXT_BLOCKS
EMPTY_PAGE_CHARS = 50


def detect_language(filename: str) -> str:
    """The language comes from the file name suffix: *_fr.pdf or *_en.pdf."""
    stem = Path(filename).stem.lower()
    if stem.endswith("_fr"):
        return "fr"
    if stem.endswith("_en"):
        return "en"
    return "unknown"


def load_documents(raw_dir=RAW_DIR) -> list[dict]:
    """Return one dict per page: {text, source, page, language}. Pages are numbered from 1."""
    pdf_files = sorted(Path(raw_dir).glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF found in {raw_dir}. Put your documents in data/raw/.")

    pages = []
    for pdf in pdf_files:
        with fitz.open(pdf) as doc:
            for number, page in enumerate(doc, start=1):
                # sort=True orders text blocks by position, which helps with multi-column brochures
                text = page.get_text("text", sort=SORT_TEXT_BLOCKS)
                pages.append(
                    {
                        "text": text,
                        "source": pdf.name,
                        "page": number,
                        "language": detect_language(pdf.name),
                    }
                )
    return pages


def summarize_documents(pages: list[dict]) -> list[dict]:
    """One row per file: language, page count, character count, nearly empty pages."""
    rows = {}
    for p in pages:
        row = rows.setdefault(
            p["source"],
            {"source": p["source"], "language": p["language"], "pages": 0, "chars": 0, "empty_pages": 0},
        )
        row["pages"] += 1
        row["chars"] += len(p["text"])
        if len(p["text"].strip()) < EMPTY_PAGE_CHARS:
            row["empty_pages"] += 1
    return list(rows.values())