"""Tavily wrapper with mock fallback.

If `TAVILY_API_KEY` is set, hit Tavily for real web search results. Otherwise
return an empty list so the researcher node falls back to LLM-only answers.
"""

from __future__ import annotations

from app.config import get_settings


def maybe_search(query: str, max_results: int = 3) -> list[str]:
    """Return source strings (URLs or snippets), or [] if no provider configured."""
    settings = get_settings()
    if not settings.tavily_api_key:
        return []

    try:
        from tavily import TavilyClient  # type: ignore

        client = TavilyClient(api_key=settings.tavily_api_key)
        result = client.search(query=query, max_results=max_results, search_depth="basic")
        return [item.get("url", "") for item in result.get("results", []) if item.get("url")]
    except Exception:  # pragma: no cover — network errors are non-fatal
        return []
