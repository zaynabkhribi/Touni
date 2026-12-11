"""Step 8b: the full question -> answer flow, with the missing-answer handling."""
import re

from src.config import MIN_SCORE, NO_INFO_MARKER, NO_INFO_MESSAGE, PLACE_FILTER, TOP_K
from src.generator import generate_answer
from src.prompting import build_prompt
from src.retriever import find_places, retrieve, retrieve_for_places


REWRITE_SYSTEM = (
    "You turn a user's message into a short search query about Tunisia. "
    "Fix spelling mistakes in place names (for example 'toze' becomes 'Tozeur', 'souse' becomes 'Sousse'). "
    "Drop personal details and keep only what the person wants to find out. "
    "Write the query in French, then ' | ', then the same query in English. "
    "Output only the query. Do not answer the question."
)


def rewrite_query(question: str) -> str:
    """Rewrite the question into a clean bilingual search query. Falls back to the original question."""
    try:
        text = generate_answer(
            [{"role": "system", "content": REWRITE_SYSTEM}, {"role": "user", "content": question}]
        ).strip()
    except Exception:
        return question
    return text.splitlines()[0] if text else question


def _cited(text: str, count: int) -> list[int]:
    """Numbers cited as [n] in the answer. If none is found, every number from 1 to count."""
    numbers = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    return [n for n in numbers if 1 <= n <= count] or list(range(1, count + 1))


def _result(question, search_query, answer, refused, reason, top_score, chunks, sources, place_filter=None):
    return {
        "search_query": search_query,
        "question": question,
        "answer": answer,
        "refused": refused,
        "reason": reason,
        "top_score": top_score,
        "chunks": chunks,
        "sources": sources,
        "place_filter": place_filter,
    }


def _refusal(question, chunks, top_score, reason, search_query=""):
    return _result(question, search_query, NO_INFO_MESSAGE, True, reason, top_score, chunks, [])


def answer_question(question: str, k: int = TOP_K, min_score: float = MIN_SCORE) -> dict:
    """Return {search_query, question, answer, refused, reason, top_score, chunks, sources, place_filter}."""
    search_query = rewrite_query(question)

    # If the question names places that have their own documents, search those documents first
    # (each place separately), then all documents.
    groups = find_places(f"{search_query} {question}") if PLACE_FILTER else []
    reason = None
    for plan in ([groups, None] if groups else [None]):
        chunks = retrieve_for_places(search_query, k, plan) if plan else retrieve(search_query, k)
        top_score = max((c["score"] for c in chunks), default=0.0)
        if not chunks or top_score < min_score:
            reason = "low_similarity"  # the best chunk is not similar enough, so the answer LLM is not called
            continue
        raw_answer = generate_answer(build_prompt(question, chunks))
        if NO_INFO_MARKER in raw_answer:
            reason = "llm_no_info"  # the LLM says the passages do not contain the answer
            continue
        sources = [
            {"ref": n, "source": chunks[n - 1]["source"], "page": chunks[n - 1]["page"],
             "score": chunks[n - 1]["score"]}
            for n in _cited(raw_answer, len(chunks))
        ]
        return _result(question, search_query, raw_answer, False, None, top_score, chunks, sources,
                       place_filter=[src for group in plan for src in group] if plan else None)

    # The corpus cannot answer: say so, with no source.
    return _refusal(question, chunks, top_score, reason, search_query)
