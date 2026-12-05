from typing import TypedDict


class Source(TypedDict):
    id: int
    url: str
    title: str
    content: str


class ResearchState(TypedDict, total=False):
    job_id: str
    topic: str
    plan: list[dict]          # [{"task": str, "query": str}]
    extra_queries: list[str]  # extra searches requested by the reviewer
    sources: list[Source]
    notes: str                # summarized findings with [n] citations
    report: str               # full markdown report
    review: dict              # {"approved": bool, "feedback": str, "extra_queries": [str]}
    review_warning: str
    revisions: int
    md_path: str
    pdf_path: str
