from langgraph.graph import END, START, StateGraph

from agents.planner import planner_node
from agents.researcher import researcher_node
from agents.reviewer import reviewer_node
from agents.writer import writer_node
from services.pdf_exporter import export_pdf
from services.report_generator import save_markdown
from tools.deduplicator import deduplicate
from tools.summarizer import summarize_sources
from workflow.state import ResearchState

# Order shown in the UI stepper (the reviewer can loop back to researcher or writer)
STAGES = ["planner", "researcher", "dedupe", "summarizer", "writer", "reviewer", "export"]


def dedupe_node(state: ResearchState) -> dict:
    return {"sources": deduplicate(state["sources"])}


def summarizer_node(state: ResearchState) -> dict:
    tasks = [p["task"] for p in state["plan"]]
    return {"notes": summarize_sources(state["topic"], tasks, state["sources"])}


def export_node(state: ResearchState) -> dict:
    md_path = save_markdown(state["job_id"], state["report"])
    pdf_path = export_pdf(state["job_id"], state["report"])
    return {"md_path": str(md_path), "pdf_path": str(pdf_path)}


def route_after_review(state: ResearchState) -> str:
    review = state["review"]
    if review.get("approved"):
        return "export"
    return "researcher" if review.get("extra_queries") else "writer"


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("planner", planner_node)
    g.add_node("researcher", researcher_node)
    g.add_node("dedupe", dedupe_node)
    g.add_node("summarizer", summarizer_node)
    g.add_node("writer", writer_node)
    g.add_node("reviewer", reviewer_node)
    g.add_node("export", export_node)

    g.add_edge(START, "planner")
    g.add_edge("planner", "researcher")
    g.add_edge("researcher", "dedupe")
    g.add_edge("dedupe", "summarizer")
    g.add_edge("summarizer", "writer")
    g.add_edge("writer", "reviewer")
    g.add_conditional_edges("reviewer", route_after_review, ["researcher", "writer", "export"])
    g.add_edge("export", END)
    return g.compile()


graph = build_graph()
