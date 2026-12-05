"""Run steps 1 to 5 and print every intermediate result the fiche asks for.

Usage: python scripts/ingest.py
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src import chunking
from src.chunking import chunk_documents
from src.embeddings import embedding_dimension
from src.loader import load_documents, summarize_documents
from src.preprocess import find_repeated_lines, preprocess_pages
from src.vectorstore import build_index


def title(text: str) -> None:
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def main() -> None:
    title("1. LOADING (src/loader.py: load_documents)")
    pages = load_documents()
    print(f"{'Document':35} {'Lang':5} {'Pages':>6} {'Chars':>9} {'Empty pages':>12}")
    for row in summarize_documents(pages):
        print(f"{row['source']:35} {row['language']:5} {row['pages']:>6} {row['chars']:>9} {row['empty_pages']:>12}")
    print(f"Total pages: {len(pages)}")

    title("2. PARSING AND PREPROCESSING (src/preprocess.py: preprocess_pages)")
    repeated = find_repeated_lines(pages)
    if repeated:
        for source, lines in repeated.items():
            print(f"Repeated lines removed in {source}: {lines[:5]}")
    else:
        print("No repeated header or footer lines found.")
    cleaned = preprocess_pages(pages)
    before = sum(len(p["text"]) for p in pages)
    after = sum(len(p["text"]) for p in cleaned)
    print(f"Characters before: {before} | after: {after} | pages kept: {len(cleaned)}/{len(pages)}")
    index = min(2, len(pages) - 1)
    sample_raw = pages[index]
    sample_clean = next((p for p in cleaned if p["source"] == sample_raw["source"] and p["page"] == sample_raw["page"]), None)
    print(f"\n--- RAW text, {sample_raw['source']} page {sample_raw['page']} (first 600 chars) ---")
    print(sample_raw["text"][:600])
    if sample_clean:
        print(f"\n--- CLEAN text, same page (first 600 chars) ---")
        print(sample_clean["text"][:600])

    title("3. CHUNKING AND METADATA (src/chunking.py: chunk_documents)")
    chunks = chunk_documents(cleaned)
    print(f"chunk_size={config.CHUNK_SIZE} | chunk_overlap={config.CHUNK_OVERLAP} | unit=characters")
    print(f"Total chunks: {len(chunks)}")
    print(f"Contact-list chunks skipped (phones, faxes, emails): {chunking.LAST_SKIPPED_NOISE}")
    for source, n in Counter(c["metadata"]["source"] for c in chunks).items():
        print(f"  {source}: {n} chunks")
    for c in (chunks[0], chunks[len(chunks) // 2]):
        print(f"\n--- chunk {c['id']} ---")
        print("metadata:", c["metadata"])
        print(c["text"])

    title("4-5. EMBEDDINGS AND INDEXING (src/embeddings.py, src/vectorstore.py: build_index)")
    print(f"Embedding model: {config.EMBED_MODEL}")
    print(f"Vector dimension: {embedding_dimension()}")
    collection = build_index(chunks)
    print(f"Vector store: Chroma (persistent, HNSW index, cosine distance) in {config.CHROMA_DIR.name}/")
    print(f"Vectors indexed: {collection.count()}")


if __name__ == "__main__":
    main()