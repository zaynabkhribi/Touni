"""Step 8b: the full question -> answer flow, with the missing-answer handling and the web fallback."""
import re

from src.config import ENABLE_WEB_FALLBACK, MIN_SCORE, NO_INFO_MARKER, NO_INFO_MESSAGE, PLACE_FILTER, TOP_K
from src.generator import generate_answer
from src.prompting import build_classify_prompt, build_prompt, build_web_prompt, web_notice
from src.retriever import find_places, retrieve, retrieve_for_places
from src.websearch import web_search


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


def is_about_tunisia(question: str) -> bool:
    """Ask the LLM whether the question has a link with Tunisia. Any failure counts as 'no'."""
    try:
        verdict = generate_answer(build_classify_prompt(question)).strip().upper()
    except Exception:
        return False
    return verdict.startswith("YES")


def web_query(question: str, search_query: str) -> str:
    """Build the web query from the English half of the rewritten query, and make sure it mentions Tunisia."""
    english = search_query.split("|")[-1].strip() if "|" in search_query else search_query.strip()
    query = english or question
    return query if "tunis" in query.lower() else f"{query} Tunisia"


def _cited(text: str, count: int) -> list[int]:
    """Numbers cited as [n] in the answer. If none is found, every number from 1 to count."""
    numbers = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    return [n for n in numbers if 1 <= n <= count] or list(range(1, count + 1))


def _result(question, search_query, answer, refused, reason, top_score, chunks, sources,
            from_web=False, notice="", web_results=None, place_filter=None):
    return {
        "search_query": search_query,
        "question": question,
        "answer": answer,
        "refused": refused,
        "reason": reason,
        "top_score": top_score,
        "chunks": chunks,
        "sources": sources,
        "from_web": from_web,
        "web_notice": notice,
        "web_results": web_results or [],
        "place_filter": place_filter,
    }


def _refusal(question, chunks, top_score, reason, search_query="", web_results=None):
    return _result(question, search_query, NO_INFO_MESSAGE, True, reason, top_score, chunks, [],
                   web_results=web_results)


def answer_question(question: str, k: int = TOP_K, min_score: float = MIN_SCORE,
                    allow_web: bool = ENABLE_WEB_FALLBACK) -> dict:
    """Return {search_query, question, answer, refused, reason, top_score, chunks, sources,
    from_web, web_notice, web_results}."""
    search_query = rewrite_query(question)

    # Step A: try to answer from the corpus. If the question names places that have their own documents,
    # search those documents first (each place separately), then all documents.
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

    # Step B: the corpus cannot answer. Without the web fallback, say so.
    if not allow_web:
        return _refusal(question, chunks, top_score, reason, search_query)

    # Step C: questions with no link to Tunisia are refused.
    if not is_about_tunisia(question):
        return _refusal(question, chunks, top_score, "off_topic", search_query)

    # Step D: a question about Tunisia that the documents do not cover: search the web and say so.
    results = web_search(web_query(question, search_query))
    if not results:  # the rewritten query may be too long or odd: retry with the user's own words
        plain = question if "tunis" in question.lower() else f"{question} Tunisia"
        results = web_search(plain)
    if not results:
        return _refusal(question, chunks, top_score, "web_failed", search_query)
    raw_answer = generate_answer(build_web_prompt(question, results))
    if NO_INFO_MARKER in raw_answer:
        return _refusal(question, chunks, top_score, "web_no_info", search_query, results)
    sources = [
        {"ref": n, "source": results[n - 1]["title"], "url": results[n - 1]["url"]}
        for n in _cited(raw_answer, len(results))
    ]
    return _result(question, search_query, raw_answer, False, None, top_score, chunks, sources,
                   from_web=True, notice=web_notice(question), web_results=results)