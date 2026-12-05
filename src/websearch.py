"""Web fallback: web search through the ddgs package (no API key needed)."""
from src.config import WEB_MAX_RESULTS


def web_search(query: str, max_results: int = WEB_MAX_RESULTS) -> list[dict]:
    """Return [{title, url, snippet}]. An empty list means the search failed or found nothing."""
    try:
        from ddgs import DDGS

        raw = DDGS(timeout=10).text(query, max_results=max_results)
    except Exception as error:
        print(f"[web_search] failed for {query!r}: {error}")  # shown in the terminal, not in the app
        return []
    if not raw:
        print(f"[web_search] no results for {query!r}")
    results = []
    for r in raw or []:
        url = r.get("href") or r.get("url") or ""
        snippet = r.get("body") or r.get("snippet") or ""
        # Web content is untrusted: keep only normal web links (no javascript: or data: addresses).
        if url.startswith(("http://", "https://")) and snippet:
            results.append({"title": r.get("title") or url, "url": url, "snippet": snippet})
    return results