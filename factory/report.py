"""Turn a run's ledger into the numbers the presentation quotes."""
from __future__ import annotations

import json
import sys
from collections import defaultdict

from . import config
from .metrics import run_dir


def build(run_id: str) -> dict:
    path = run_dir(run_id) / "metrics.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    calls = [r for r in rows if r["kind"] == "llm_call"]
    tools = [r for r in rows if r["kind"] == "tool"]
    turns = [r for r in rows if r["kind"] == "turn_start"]
    per_role = defaultdict(
        lambda: {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0, "latency_ms": 0}
    )
    for c in calls:
        r = per_role[c["role"]]
        r["calls"] += 1
        r["prompt_tokens"] += c["prompt_tokens"]
        r["completion_tokens"] += c["completion_tokens"]
        r["cost_usd"] = round(r["cost_usd"] + c["cost_usd"], 6)
        r["latency_ms"] += c["latency_ms"]
    wall = round(max(r["ts"] for r in rows) - min(r["ts"] for r in rows), 1) if rows else 0
    model_time = round(sum(c["latency_ms"] for c in calls) / 1000, 1)
    state_file = run_dir(run_id) / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    return {
        "run_id": run_id,
        "wall_seconds": wall,
        "model_seconds": model_time,
        "llm_calls": len(calls),
        "turns": len(turns),
        "tool_calls": len(tools),
        "prompt_tokens": sum(c["prompt_tokens"] for c in calls),
        "completion_tokens": sum(c["completion_tokens"] for c in calls),
        "cost_usd_list_price": round(sum(c["cost_usd"] for c in calls), 6),
        "per_role": {k: {**v, "model": config.MODELS[k]} for k, v in per_role.items()},
        "state": state,
    }


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1]), indent=2))
