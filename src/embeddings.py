"""Step 4 (Embeddings): multilingual-e5-small.

E5 models expect a prefix: "passage: " for documents and "query: " for questions.
Vectors are normalized, so a dot product equals the cosine similarity.
"""
from src.config import EMBED_MODEL

_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def embed_passages(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    vectors = get_model().encode(
        [f"passage: {t}" for t in texts],
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=len(texts) > 64,
    )
    return vectors.tolist()


def embed_query(question: str) -> list[float]:
    vector = get_model().encode([f"query: {question}"], normalize_embeddings=True)
    return vector[0].tolist()


def embedding_dimension() -> int:
    return get_model().get_sentence_embedding_dimension()