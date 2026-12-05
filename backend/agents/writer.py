import config
from services.report_generator import build_report
from tools.llm import chat
from workflow.state import ResearchState

import logging


SYSTEM = """You are a professional report writer. Using ONLY the research notes, write the body of a report in Markdown with
exactly these sections: ## Executive Summary, ## Key Findings, ## Detailed Analysis (use ### subsections), ## Conclusion.
Rules:
- Cite every factual claim inline with its source number, e.g. [1] or [2][5].
- Only use source numbers that appear in the notes. Never invent sources.
- Do not write a References section or a title; they are added automatically.
- Be concise, specific and neutral."""

def writer_node(state: ResearchState) -> dict:
    feedback = state.get("review", {}).get("feedback", "")
    
    notes = state.get("notes", "")[:config.MAX_NOTE_CHARS]
    logging.getLogger(__name__).warning("NOTES (%d chars): %s", len(notes), notes[:1500])
    user = f"Topic: {state['topic']}\n\nResearch notes:\n{notes}"
    if feedback:
        user += f"\n\nReviewer feedback to address:\n{feedback[:500]}"

    body = chat(SYSTEM, user, model=config.STRONG_MODEL, temperature=0.4, max_tokens=1800)
    return {"report": build_report(state["topic"], body, state["sources"])}
