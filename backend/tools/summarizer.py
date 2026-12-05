import config
from tools.llm import chat

SYSTEM = (
    "You are a research analyst. From the numbered sources, write concise research notes "
    "as bullet points. Every bullet MUST end with the source number(s) it came from, like [2] or [1][4]. "
    "Group bullets under the sub-task headings you are given. Never invent facts and never cite a number "
    "that is not in the source list."
)


def summarize_sources(topic: str, subtasks: list[str], sources: list[dict]) -> str:
    selected = sources[:config.MAX_SOURCES_FOR_SUMMARY]
    block = "\n\n".join(
        f"[{source['id']}] {source['title'][:160]}\n{source['content'][:config.MAX_SOURCE_CHARS]}"
        for source in selected
    )
    task_list = "\n- ".join(task[:120] for task in subtasks[:4])
    user = f"Topic: {topic[:300]}\nSub-tasks:\n- {task_list}\n\nSources:\n{block}"
    if len(sources) > len(selected):
        user += f"\n\nUse the selected {len(selected)} sources; {len(sources) - len(selected)} additional sources were omitted to keep the research concise."
    return chat(SYSTEM, user, model=config.FAST_MODEL, max_tokens=900)
