import logging
import re

import config
from tools.llm import chat_json
from workflow.state import ResearchState

logger = logging.getLogger(__name__)

SYSTEM = """You are a strict report reviewer. Check completeness, readability, and citation quality
(every claim cited, citations match the references). Respond as
{"approved": true|false, "feedback": "specific fixes", "extra_queries": ["web searches to fill real gaps, or empty"]}.
Approve if the report is good enough to publish; do not nitpick."""


def reviewer_node(state: ResearchState) -> dict:
    revisions = state.get("revisions", 0) + 1
    report = state["report"][:config.MAX_REVIEW_CHARS]
    try:
        review = chat_json(
            SYSTEM,
            f"Topic: {state['topic'][:300]}\n\nReport:\n{report}",
            model=config.FAST_MODEL,
            max_tokens=500,
        )
    except Exception as exc:
        detail = _safe_error_detail(exc)
        logger.warning("Automated review skipped: %s: %s", type(exc).__name__, detail)
        return {
            "review": {
                "approved": True,
                "feedback": f"Automated review was skipped: {detail}",
                "extra_queries": [],
            },
            "revisions": revisions,
            "extra_queries": [],
            "review_warning": f"Automated review skipped ({detail}); report exported without that review.",
        }
    review.setdefault("extra_queries", [])
    if revisions > config.MAX_REVISIONS:  # hard stop so the loop always ends
        review["approved"] = True
    return {"review": review, "revisions": revisions, "extra_queries": review["extra_queries"][:2]}


def _safe_error_detail(error: Exception) -> str:
    detail = " ".join(str(error).split())
    detail = re.sub(r"\b(gsk_[A-Za-z0-9_-]+|tvly-[A-Za-z0-9_-]+)\b", "[redacted key]", detail)
    detail = re.sub(r"(?i)bearer\s+\S+", "Bearer [redacted]", detail)
    if not detail:
        detail = type(error).__name__
    return detail[:240]
