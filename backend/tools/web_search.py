import httpx

import config


def web_search(query: str, max_results: int | None = None) -> list[dict]:
    """Search with Tavily. Returns [{url, title, content}]."""
    if not config.TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is not set")
    resp = httpx.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {config.TAVILY_API_KEY}"},
        json={
            "query": query,
            "max_results": max_results or config.RESULTS_PER_QUERY,
            "search_depth": "advanced",
        },
        timeout=40,
    )
    resp.raise_for_status()
    return [
        {"url": r["url"], "title": r.get("title") or r["url"], "content": r.get("content", "")}
        for r in resp.json().get("results", [])
        if r.get("content")
    ]
