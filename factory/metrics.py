"""Append-only JSONL ledger for every model call and every stage boundary."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from . import config


def run_dir(run_id: str) -> Path:
    d = config.RUNS_DIR / run_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def log_event(run_id: str, kind: str, **fields) -> None:
    """One line, one write, O_APPEND: safe across the four agent processes."""
    record = {"ts": time.time(), "iso": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "run_id": run_id, "kind": kind}
    record.update(fields)
    path = run_dir(run_id) / "metrics.jsonl"
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line)
    finally:
        os.close(fd)


def log_call(run_id: str, role: str, model: str, usage: dict, latency_ms: int, step: int) -> float:
    pin = int(usage.get("prompt_tokens", 0) or 0)
    pout = int(usage.get("completion_tokens", 0) or 0)
    price_in, price_out = config.PRICES.get(model, (0.0, 0.0))
    cost = (pin / 1_000_000) * price_in + (pout / 1_000_000) * price_out
    log_event(
        run_id,
        "llm_call",
        role=role,
        model=model,
        step=step,
        prompt_tokens=pin,
        completion_tokens=pout,
        cost_usd=round(cost, 6),
        latency_ms=latency_ms,
    )
    return cost


def state_path(run_id: str) -> Path:
    return run_dir(run_id) / "state.json"


def load_state(run_id: str) -> dict:
    p = state_path(run_id)
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            return {}
    return {}


def save_state(run_id: str, state: dict) -> None:
    state_path(run_id).write_text(json.dumps(state, indent=2))
