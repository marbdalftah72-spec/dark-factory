"""Foreman: post a work order into the factory room as the intake identity."""
from __future__ import annotations

import argparse
import asyncio
import uuid

from band.client.rest import AsyncRestClient, ChatMessageRequest
from band.platform.posting import post_message

from . import config


def _foreman_key() -> str:
    text = (config.ROOT / "agent_config.yaml").read_text()
    block = text.split("foreman:", 1)[1]
    for line in block.splitlines():
        if "api_key:" in line:
            return line.split("api_key:", 1)[1].strip().strip('"')
    raise RuntimeError("foreman key not found")


async def submit(spec: str, run_id: str, room: str) -> str:
    from .metrics import run_dir
    import json

    (run_dir(run_id) / "run.json").write_text(
        json.dumps({"run_id": run_id, "room": room, "spec": spec, "submitted_at": __import__("time").time()}, indent=2)
    )
    rest = AsyncRestClient(api_key=_foreman_key())
    content = (
        f"@{config.HANDLES['architect']}\n"
        f"RUN: {run_id}\nFROM: foreman\nTO: architect\nROUND: 0\n---\n"
        f"WORK ORDER {run_id}\n\n{spec.strip()}\n\n"
        "Deliver a working, tested artifact under this run's directory. "
        "Hand off to the coder when the plan is written."
    )
    request = ChatMessageRequest(content=content, mentions=[{"handle": config.HANDLES["architect"]}])
    sent = await post_message(rest=rest, room_id=room, request=request)
    print(f"work order {run_id} posted: {sent.id if sent else 'no id'}")
    return run_id


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec-file", required=True)
    ap.add_argument("--run-id", default=None)
    args = ap.parse_args()
    spec = open(args.spec_file).read()
    run_id = args.run_id or f"r-{uuid.uuid4().hex[:8]}"
    asyncio.run(submit(spec, run_id, config.room_id()))
    print(run_id)
