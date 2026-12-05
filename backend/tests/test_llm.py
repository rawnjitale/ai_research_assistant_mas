import pytest

from tools import llm
from tools import summarizer
from agents import reviewer
from workflow.graph import route_after_review


def test_chat_json_repairs_malformed_response(monkeypatch):
    responses = iter(['{"approved":', '{"approved": true}'])
    calls = []

    def fake_chat(*args, **kwargs):
        calls.append(kwargs)
        return next(responses)

    monkeypatch.setattr(llm, "chat", fake_chat)

    assert llm.chat_json("review", "report") == {"approved": True}
    assert all(call["response_format"] == {"type": "json_object"} for call in calls)


def test_reviewer_exports_report_when_review_call_fails(monkeypatch):
    def invalid_review(*args, **kwargs):
        raise RuntimeError("The provider daily token quota is exhausted")

    monkeypatch.setattr(reviewer, "chat_json", invalid_review)
    result = reviewer.reviewer_node({"topic": "topic", "report": "report", "sources": []})

    assert result["review"]["approved"] is True
    assert result["extra_queries"] == []
    assert "daily token quota is exhausted" in result["review_warning"]
    assert "exported" in result["review_warning"]
    assert route_after_review({"review": result["review"]}) == "export"


def test_reviewer_error_detail_redacts_api_keys():
    detail = reviewer._safe_error_detail(RuntimeError("429 Bearer secret gsk_abc123"))

    assert "secret" not in detail
    assert "gsk_abc123" not in detail
    assert "[redacted]" in detail
    assert "[redacted key]" in detail


def test_chat_json_reports_invalid_repair(monkeypatch):
    monkeypatch.setattr(llm, "chat", lambda *args, **kwargs: "not json")

    with pytest.raises(ValueError, match="after one repair attempt"):
        llm.chat_json("review", "report")


def test_detects_daily_token_limit():
    assert llm._is_daily_token_limit(
        Exception("Rate limit reached for tokens per day (TPD): limit 200000")
    )


def test_does_not_treat_short_window_rate_limit_as_daily_limit():
    assert not llm._is_daily_token_limit(Exception("Rate limit reached for tokens per minute"))


def test_summarizer_bounds_source_count_and_content(monkeypatch):
    monkeypatch.setattr(summarizer.config, "MAX_SOURCES_FOR_SUMMARY", 2)
    monkeypatch.setattr(summarizer.config, "MAX_SOURCE_CHARS", 5)
    captured = {}

    def fake_chat(system, user, **kwargs):
        captured["user"] = user
        captured.update(kwargs)
        return "notes"

    monkeypatch.setattr(summarizer, "chat", fake_chat)
    sources = [
        {"id": index, "title": f"Source {index}", "content": "abcdefgh", "url": f"https://{index}.example"}
        for index in range(1, 4)
    ]

    assert summarizer.summarize_sources("topic", ["task"], sources) == "notes"
    assert "[1] Source 1\nabcde" in captured["user"]
    assert "[2] Source 2\nabcde" in captured["user"]
    assert "[3] Source 3" not in captured["user"]
    assert captured["max_tokens"] == 900