import config
from tools.llm import chat_json
from workflow.state import ResearchState

SYSTEM = (
    "You are a research planner. Break the topic into exactly 4 focused sub-tasks that together give a complete, "
    'balanced report. Respond as {"subtasks":[{"task":"...","query":"a web search query"}]}.'
)


def planner_node(state: ResearchState) -> dict:
    data = chat_json(SYSTEM, f"Topic: {state['topic']}", model=config.FAST_MODEL, max_tokens=350)
    plan = [{"task": t["task"], "query": t["query"]} for t in data["subtasks"]][:4]
    return {"plan": plan, "sources": [], "revisions": 0, "extra_queries": []}
