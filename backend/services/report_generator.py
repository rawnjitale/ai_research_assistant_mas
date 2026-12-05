import re
from datetime import date
from pathlib import Path

import config


def build_report(topic: str, body: str, sources: list[dict]) -> str:
    """Assemble the final markdown. Citations to unknown source ids are stripped (no invented references),
    and References lists exactly the sources that were cited."""
    valid = {s["id"] for s in sources}
    body = re.sub(r"\[(\d+)\]", lambda m: m.group(0) if int(m.group(1)) in valid else "", body)
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", body)}) or sorted(valid)
    by_id = {s["id"]: s for s in sources}
    refs = "\n".join(f"{n}. [{by_id[n]['title']}]({by_id[n]['url']})" for n in cited)
    return f"# {topic}\n\n*Generated on {date.today():%d %B %Y}*\n\n{body.strip()}\n\n## References\n\n{refs}\n"


def save_markdown(job_id: str, markdown: str) -> Path:
    path = config.REPORTS_DIR / f"{job_id}.md"
    path.write_text(markdown, encoding="utf-8")
    return path
