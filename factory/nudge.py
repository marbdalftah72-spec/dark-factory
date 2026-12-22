"""Re-dispatch a turn to one seat (used when a provider error ate the handoff)."""
from __future__ import annotations

import argparse
import asyncio

from band.client.rest import AsyncRestClient, ChatMessageRequest
from band.platform.posting import post_message

from . import config
from .submit import _foreman_key


async def nudge(role: str, run_id: str, frm: str, text: str) -> None:
    rest = AsyncRestClient(api_key=_foreman_key())
    handle = config.HANDLES[role]
    content = f"@{handle}\nRUN: {run_id}\nFROM: {frm}\nTO: {role}\nROUND: 0\n---\n{text}"
    request = ChatMessageRequest(content=content, mentions=[{"handle": handle}])
    sent = await post_message(rest=rest, room_id=config.room_id(), request=request)
    print(f"nudged {role}: {sent.id if sent else 'no id'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("role")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--from", dest="frm", default="foreman")
    ap.add_argument("--text", default="Please continue this run from where the last turn stopped.")
    a = ap.parse_args()
    asyncio.run(nudge(a.role, a.run_id, a.frm, a.text))
