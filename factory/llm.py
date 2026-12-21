"""Minimal Groq client: OpenAI-compatible chat completions with retries and a token ledger."""
from __future__ import annotations

import asyncio
import time

import httpx

from . import config
from .metrics import log_call

class ToolUseFailed(RuntimeError):
    """The provider rejected the model's tool call because its arguments were not valid JSON."""


_client: httpx.AsyncClient | None = None


def client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=180.0)
    return _client


async def chat(
    *,
    run_id: str,
    role: str,
    model: str,
    messages: list[dict],
    tools: list[dict] | None = None,
    step: int = 0,
    temperature: float = 0.2,
    max_tokens: int = 6000,
) -> dict:
    payload: dict = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"
    headers = {"Authorization": f"Bearer {config.groq_key()}", "Content-Type": "application/json"}

    last_error = ""
    for attempt in range(5):
        started = time.time()
        try:
            resp = await client().post(config.GROQ_URL, json=payload, headers=headers)
        except httpx.HTTPError as exc:  # network hiccup
            last_error = f"{type(exc).__name__}: {exc}"
            await asyncio.sleep(2 + attempt * 3)
            continue
        latency_ms = int((time.time() - started) * 1000)
        if resp.status_code == 200:
            body = resp.json()
            log_call(run_id, role, model, body.get("usage", {}) or {}, latency_ms, step)
            return body
        last_error = f"HTTP {resp.status_code}: {resp.text[:400]}"
        if resp.status_code == 400 and "tool_use_failed" in resp.text:
            raise ToolUseFailed(last_error)
        if resp.status_code == 429:
            await asyncio.sleep(20 + attempt * 20)
            continue
        if resp.status_code in (500, 502, 503, 504):
            await asyncio.sleep(5 + attempt * 5)
            continue
        break
    raise RuntimeError(f"groq call failed for {role}/{model}: {last_error}")
