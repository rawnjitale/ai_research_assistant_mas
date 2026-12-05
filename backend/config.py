import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


# Any OpenAI-compatible endpoint works (OpenAI, Gemini, DeepSeek, Ollama, vLLM...)
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL") or None


FAST_MODEL = os.getenv("FAST_MODEL", "openai/gpt-oss-20b")
STRONG_MODEL = os.getenv("STRONG_MODEL", FAST_MODEL)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
RESULTS_PER_QUERY = int(os.getenv("RESULTS_PER_QUERY", "2"))
DEDUPE_THRESHOLD = float(os.getenv("DEDUPE_THRESHOLD", "0.8"))
MAX_REVISIONS = int(os.getenv("MAX_REVISIONS", "1"))
MAX_SOURCES_FOR_SUMMARY = int(os.getenv("MAX_SOURCES_FOR_SUMMARY", "10"))
MAX_SOURCE_CHARS = int(os.getenv("MAX_SOURCE_CHARS", "600"))
MAX_NOTE_CHARS = int(os.getenv("MAX_NOTE_CHARS", "8000"))
MAX_REVIEW_CHARS = int(os.getenv("MAX_REVIEW_CHARS", "6000"))
LLM_MAX_OUTPUT_TOKENS = int(os.getenv("LLM_MAX_OUTPUT_TOKENS", "1400"))

REPORTS_DIR = Path(os.getenv("REPORTS_DIR", "reports"))
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
