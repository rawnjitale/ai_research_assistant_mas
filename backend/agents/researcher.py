from tools.web_search import web_search
from workflow.state import ResearchState


def researcher_node(state: ResearchState) -> dict:
    """First pass: one search per planned sub-task. Later passes: only the reviewer's extra queries."""
    extra = state.get("extra_queries") or []
    queries = extra or [p["query"] for p in state["plan"]]
    found = list(state.get("sources", []))
    for q in queries:
        try:
            for r in web_search(q):
                found.append({"id": 0, **r})
        except Exception as exc:  # one failed search should not kill the job
            print(f"search failed for {q!r}: {exc}")
    if not found:
        raise RuntimeError("No search results found. Check TAVILY_API_KEY and the topic.")
    return {"sources": found, "extra_queries": []}
