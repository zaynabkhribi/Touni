"""Step 3 (Chunking and metadata): split each page into chunks that keep their source and page."""
import re
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS


# A chunk that is mostly phone numbers, faxes and emails (address lists) says nothing useful about tourism,
# but it still scores high against broad questions. Such chunks are not indexed.
MAX_DIGIT_RATIO = 0.25  # share of digits among the non-space characters
MAX_CONTACT_MARKERS = 3  # number of "Tél", "Fax" and "@" in one chunk
CONTACT_PATTERN = re.compile(r"t[ée]l\s*:|fax\s*:|@", re.IGNORECASE)


def is_contact_noise(text: str) -> bool:
    """True when the chunk looks like a list of phone numbers, faxes and emails."""
    compact = re.sub(r"\s", "", text)
    if not compact:
        return True
    digit_ratio = sum(ch.isdigit() for ch in compact) / len(compact)
    markers = len(CONTACT_PATTERN.findall(text))
    return digit_ratio > MAX_DIGIT_RATIO or markers >= MAX_CONTACT_MARKERS


LAST_SKIPPED_NOISE = 0  # number of contact-list chunks skipped by the last call, printed by scripts/ingest.py


def chunk_documents(pages: list[dict], chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict]:
    """Return a list of {id, text, metadata}. Chunks never cross a page boundary,
    so the page number stored in the metadata is always exact."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", "; ", ", ", " ", ""],
    )
    global LAST_SKIPPED_NOISE
    LAST_SKIPPED_NOISE = 0
    chunks = []
    for p in pages:
        counter = 0
        for piece in splitter.split_text(p["text"]):
            piece = piece.strip()
            if len(piece) < MIN_CHUNK_CHARS:
                continue
            if is_contact_noise(piece):
                LAST_SKIPPED_NOISE += 1
                continue
            chunk_id = f"{Path(p['source']).stem}_p{p['page']}_c{counter}"
            chunks.append(
                {
                    "id": chunk_id,
                    "text": piece,
                    "metadata": {
                        "source": p["source"],
                        "page": p["page"],
                        "language": p["language"],
                        "chunk_id": chunk_id,
                    },
                }
            )
            counter += 1
    return chunks