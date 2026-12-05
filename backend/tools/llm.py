"""Thin wrapper around any OpenAI-compatible chat API."""
import json
import logging
import re
import time

from openai import BadRequestError, OpenAI, RateLimitError

import config

logger = logging.getLogger(__name__)

_client: OpenAI | None = None


def chat(
    system: str,
    user: str,
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int | None = None,
    response_format: dict | None = None,
) -> str:
    retries = 3
    for attempt in range(retries):
        try:
            kwargs = dict(
                model=model or config.FAST_MODEL,
                temperature=temperature,
                max_tokens=max_tokens or config.LLM_MAX_OUTPUT_TOKENS,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                extra_body={"reasoning_effort": "low"},
            )
            if response_format:
                kwargs["response_format"] = response_format
            resp = _get().chat.completions.create(**kwargs)
            return resp.choices[0].message.content or ""
        except RateLimitError as e:
            if _is_daily_token_limit(e):
                raise RuntimeError(
                    "The provider's daily token quota is exhausted for this model. "
                    "Wait for the quota to reset or configure FAST_MODEL and STRONG_MODEL "
                    "to models available under your provider plan."
                ) from e
            if attempt == retries - 1:
                raise
            time.sleep(5)  # let the TPM sliding window clear
    return ""


def _is_daily_token_limit(error: Exception) -> bool:
    message = str(error).lower()
    return "tokens per day" in message or "tokens per day (tpd)" in message


def _get() -> OpenAI:
    global _client
    if _client is None:
        if not config.LLM_API_KEY:
            raise RuntimeError("LLM_API_KEY is not set")
        _client = OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_BASE_URL)
    return _client


def chat_json(
    system: str,
    user: str,
    model: str | None = None,
    max_tokens: int = 1500,
) -> dict:
    """Ask for JSON and parse it tolerantly (handles ``` fences and stray prose)."""
    json_system = system + "\nReturn ONLY valid JSON. No markdown fences."
    json_mode = {"type": "json_object"}

    # 1) Try with JSON mode; if the provider rejects the output (400), retry without it.
    try:
        raw = chat(json_system, user, model, temperature=0.2,
                   max_tokens=max_tokens, response_format=json_mode)
    except BadRequestError as e:
        logger.warning("JSON mode rejected (400), retrying without it: %s", str(e)[:300])
        raw = chat(json_system, user, model, temperature=0.2,
                   max_tokens=max_tokens, response_format=None)

    try:
        return _parse_json_object(raw)
    except ValueError:
        logger.warning("Bad JSON, raw=%r", raw[:300])

    # 2) One repair attempt, also without JSON mode so it cannot 400.
    repair_system = (
        "You repair malformed JSON. Return exactly one valid JSON object, "
        "preserving the intended values. Do not add markdown or explanation."
    )
    repaired = chat(
        repair_system,
        f"Malformed response to repair:\n{raw}",
        model,
        temperature=0,
        max_tokens=max_tokens,
        response_format=None,
    )
    try:
        return _parse_json_object(repaired)
    except ValueError as error:
        raise ValueError("The model returned invalid JSON after one repair attempt") from error


def _parse_json_object(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.S)
        if not match:
            raise ValueError("The model response did not contain a JSON object")
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}") from e
    if not isinstance(value, dict):
        raise ValueError("The model response was JSON, but not a JSON object")
    return value