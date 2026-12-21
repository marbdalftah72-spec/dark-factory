"""Start every seat, open a run with a work order, wait for the factory to close it."""
from __future__ import annotations

import argparse
import asyncio
import time
from contextlib import AsyncExitStack

from band import Agent, configure_logging

from . import config
from .adapter import FactoryAdapter
from .metrics import load_state
from .submit import submit

import logging

configure_logging(logging.INFO)
ROLES = ["architect", "coder", "reviewer", "verifier"]


async def main(spec_file: str, run_id: str, timeout: int) -> None:
    adapters = {role: FactoryAdapter(role) for role in ROLES}
    async with AsyncExitStack() as stack:
        agents = {}
        for role, adapter in adapters.items():
            agents[role] = await stack.enter_async_context(Agent.from_config(role, adapter=adapter))
            print(f"[{role}] connected", flush=True)
        tasks = [asyncio.create_task(agents[r].run_forever(), name=r) for r in agents]
        await asyncio.sleep(6)
        spec = open(spec_file).read()
        await submit(spec, run_id, config.room_id())
        deadline = time.time() + timeout
        status = None
        while time.time() < deadline:
            await asyncio.sleep(5)
            state = load_state(run_id)
            status = state.get("status")
            if status in ("done", "partial"):
                await asyncio.sleep(10)
                break
        print(f"[run {run_id}] final status: {status}", flush=True)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec-file", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    asyncio.run(main(a.spec_file, a.run_id, a.timeout))
