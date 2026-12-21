"""Run one factory seat as its own process, connected to Band as that agent."""
from __future__ import annotations

import argparse
import asyncio
import logging

from band import Agent, configure_logging

from .adapter import FactoryAdapter

configure_logging(logging.INFO)


async def main(role: str) -> None:
    adapter = FactoryAdapter(role)
    print(f"[{role}] connecting to Band on {adapter.model}", flush=True)
    async with Agent.from_config(role, adapter=adapter) as agent:
        await agent.run_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=["architect", "coder", "reviewer", "verifier"])
    args = ap.parse_args()
    asyncio.run(main(args.role))
