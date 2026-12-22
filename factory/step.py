"""Run one seat for one turn and exit: lets the pipeline advance inside a short command budget."""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import time

from band import Agent, configure_logging

from . import config
from .adapter import FactoryAdapter
from .metrics import run_dir

configure_logging(logging.WARNING)


def last_end(run_id: str, role: str) -> float:
    path = run_dir(run_id) / "metrics.jsonl"
    if not path.exists():
        return 0.0
    ts = 0.0
    for line in path.read_text().splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("role") == role and row.get("kind") in ("turn_end", "turn_error"):
            ts = max(ts, row["ts"])
    return ts


async def main(role: str, run_id: str, budget: int) -> None:
    adapter = FactoryAdapter(role)
    started = time.time()
    before = last_end(run_id, role)
    async with Agent.from_config(role, adapter=adapter) as agent:
        task = asyncio.create_task(agent.run_forever(), name=role)
        deadline = time.time() + budget
        while time.time() < deadline:
            await asyncio.sleep(3)
            if last_end(run_id, role) > before:
                print(f"[{role}] turn finished after {int(time.time() - started)}s", flush=True)
                await asyncio.sleep(2)
                break
        else:
            print(f"[{role}] budget spent without a finished turn", flush=True)
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=["architect", "coder", "reviewer", "verifier"])
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--budget", type=int, default=100)
    a = ap.parse_args()
    asyncio.run(main(a.role, a.run_id, a.budget))
