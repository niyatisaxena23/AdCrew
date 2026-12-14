"""Provider-agnostic LLM client (Anthropic or any OpenAI-compatible API) returning parsed JSON."""
import json
import re

import httpx

from config import settings


class LLMError(Exception):
    """Raised for API failures or unparseable model output (the workflow retries these)."""


def is_demo() -> bool:
    return settings.active_provider() == "demo"


def parse_json(text: str) -> dict:
    """Extract a JSON object from a model reply, tolerating code fences / chatter."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise LLMError("Model did not return a JSON object")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        raise LLMError(f"Invalid JSON from model: {e}") from e


def _anthropic(system: str, user: str, max_tokens: int) -> str:
    r = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": settings.anthropic_key, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
        json={"model": settings.anthropic_model, "max_tokens": max_tokens, "system": system,
              "messages": [{"role": "user", "content": user}]},
        timeout=120,
    )
    if r.status_code >= 400:
        raise LLMError(f"Anthropic API error {r.status_code}: {r.text[:300]}")
    return "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")


def _openai(system: str, user: str, max_tokens: int) -> str:
    body = {"model": settings.openai_model, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if "api.openai.com" in settings.openai_base:
        body["response_format"] = {"type": "json_object"}
    r = httpx.post(f"{settings.openai_base}/chat/completions",
                   headers={"Authorization": f"Bearer {settings.openai_key}"}, json=body, timeout=120)
    if r.status_code >= 400:
        raise LLMError(f"LLM API error {r.status_code}: {r.text[:300]}")
    return r.json()["choices"][0]["message"]["content"]


def complete_json(system: str, user: str, max_tokens: int = 4096) -> dict:
    provider = settings.active_provider()
    try:
        if provider == "anthropic":
            text = _anthropic(system, user, max_tokens)
        elif provider == "openai":
            text = _openai(system, user, max_tokens)
        else:
            raise LLMError("No LLM provider configured")
    except httpx.HTTPError as e:
        raise LLMError(f"Network error calling LLM: {e}") from e
    return parse_json(text)
