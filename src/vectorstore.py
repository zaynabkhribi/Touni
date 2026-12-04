"""Step 5 (Indexing and storage): Chroma persistent store with a cosine HNSW index."""
import chromadb

from src.config import CHROMA_DIR, COLLECTION_NAME
from src.embeddings import embed_passages


def _client():
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def build_index(chunks: list[dict]):
    """Embed all chunks and (re)create the collection."""
    client = _client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass  # first run, nothing to delete
    collection = client.create_collection(COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

    vectors = embed_passages([c["text"] for c in chunks])
    batch = 500
    for i in range(0, len(chunks), batch):
        part = chunks[i : i + batch]
        collection.add(
            ids=[c["id"] for c in part],
            documents=[c["text"] for c in part],
            metadatas=[c["metadata"] for c in part],
            embeddings=vectors[i : i + batch],
        )
    return collection


def get_collection():
    return _client().get_collection(COLLECTION_NAME)


def index_exists() -> bool:
    try:
        return get_collection().count() > 0
    except Exception:
        return False