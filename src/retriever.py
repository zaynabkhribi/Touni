"""Step 6 (Retrieval): embed the question and return the Top-k closest chunks."""
from src.config import TOP_K
from src.embeddings import embed_query
from src.vectorstore import get_collection


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    """Each result: {text, source, page, language, chunk_id, score}. Score is the cosine similarity."""
    collection = get_collection()
    result = collection.query(
        query_embeddings=[embed_query(question)],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    chunks = []
    for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        chunks.append({"text": text, **meta, "score": round(1 - distance, 4)})
    return chunks