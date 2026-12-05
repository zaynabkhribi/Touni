"""Step 6 (Retrieval): embed the question and return the Top-k closest chunks."""
import re

from src.config import TOP_K
from src.embeddings import embed_query
from src.vectorstore import get_collection


def _place_keyword(source: str):
    """'sousse_fr.pdf' -> 'sousse'. General documents (names with an underscore, like brochure_generale) give None."""
    match = re.match(r"^(.*?)_(?:fr|en)(?:_.*)?\.pdf$", source, re.IGNORECASE)
    key = match.group(1).lower() if match else ""
    return key if key and "_" not in key else None


def find_places(text: str) -> list[list[str]]:
    """Source files of every place named in the text, in the order they appear.
    For example [['djerba_en.pdf'], ['sousse_fr.pdf']] for 'Que voir à Djerba et à Sousse ?'."""
    metadatas = get_collection().get(include=["metadatas"])["metadatas"]
    by_place = {}
    for source in {m["source"] for m in metadatas}:
        key = _place_keyword(source)
        if key:
            by_place.setdefault(key, []).append(source)
    lowered = text.lower()
    named = [key for key in by_place if re.search(rf"\b{re.escape(key)}\b", lowered)]
    named.sort(key=lowered.find)
    return [sorted(by_place[key]) for key in named]


def retrieve(question: str, k: int = TOP_K, sources=None) -> list[dict]:
    """Each result: {text, source, page, language, chunk_id, score}. Score is the cosine similarity.
    If `sources` is given, only chunks of those files are searched."""
    where = None
    if sources:
        where = {"source": sources[0]} if len(sources) == 1 else {"source": {"$in": list(sources)}}
    collection = get_collection()
    result = collection.query(
        query_embeddings=[embed_query(question)],
        n_results=k,
        include=["documents", "metadatas", "distances"],
        where=where,
    )
    chunks = []
    for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        chunks.append({"text": text, **meta, "score": round(1 - distance, 4)})
    return chunks


def retrieve_for_places(question: str, k: int, groups: list[list[str]]) -> list[dict]:
    """Search each place's documents separately and put the results together.
    One place: k chunks. Several places: at least 3 chunks per place, so every place is represented."""
    per_place = k if len(groups) == 1 else max(3, k // len(groups))
    chunks = []
    for sources in groups:
        chunks.extend(retrieve(question, per_place, sources))
    return chunks
