"""Step 3 (Chunking and metadata): split each page into chunks that keep their source and page."""
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS


def chunk_documents(pages: list[dict], chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict]:
    """Return a list of {id, text, metadata}. Chunks never cross a page boundary,
    so the page number stored in the metadata is always exact."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", "; ", ", ", " ", ""],
    )
    chunks = []
    for p in pages:
        counter = 0
        for piece in splitter.split_text(p["text"]):
            piece = piece.strip()
            if len(piece) < MIN_CHUNK_CHARS:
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