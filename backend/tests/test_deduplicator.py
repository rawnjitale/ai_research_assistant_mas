import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from tools.deduplicator import deduplicate
from services.report_generator import build_report


def test_dedupes_urls_and_similar_text():
    src = [
        {"id": 0, "url": "https://a.com/x/", "title": "A", "content": "solid state batteries improve energy density"},
        {"id": 0, "url": "https://www.a.com/x", "title": "A2", "content": "totally different"},
        {"id": 0, "url": "https://b.com/y", "title": "B", "content": "solid state batteries improve energy density"},
        {"id": 0, "url": "https://c.com/z", "title": "C", "content": "lithium mining environmental cost and supply chains"},
    ]
    out = deduplicate(src)
    assert [s["id"] for s in out] == [1, 2]
    assert [s["url"] for s in out] == ["https://a.com/x/", "https://c.com/z"]


def test_invalid_citations_are_stripped():
    md = build_report("T", "Claim [1] and fake [9].", [{"id": 1, "url": "https://a.com", "title": "A", "content": ""}])
    assert "[9]" not in md and "[1]" in md and "https://a.com" in md
