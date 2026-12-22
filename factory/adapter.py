"""The agent seat: a Band SimpleAdapter that thinks with an open-weight model and acts on the floor."""
from __future__ import annotations

import json
import re
import traceback
from typing import Any

from band.core.simple_adapter import SimpleAdapter
from band.core.types import PlatformMessage

from . import config, llm, roles, tools as floor
from .metrics import load_state, log_event, save_state

HEADER = re.compile(r"RUN:\s*(?P<run>[A-Za-z0-9][A-Za-z0-9._-]*)")
FROM = re.compile(r"FROM:\s*(?P<who>[A-Za-z]+)")
ROUND = re.compile(r"ROUND:\s*(?P<n>\d+)")
MENTION = re.compile(r"@[\w./-]+")


def parse_header(content: str) -> dict:
    run = HEADER.search(content)
    frm = FROM.search(content)
    rnd = ROUND.search(content)
    body = content
    if "---" in content:
        body = content.split("---", 1)[1]
    return {
        "run_id": run.group("run") if run else "unknown",
        "from": (frm.group("who") if frm else "unknown").lower(),
        "round": int(rnd.group("n")) if rnd else 0,
        "body": MENTION.sub("", body).strip(),
    }


BLOCK = re.compile(r"===FILE:\s*(?P<path>[^=\n]+?)\s*===\n(?P<body>.*?)===END===", re.S)


def parse_blocks(text: str) -> list[tuple[str, str]]:
    return [(m.group("path").strip(), m.group("body")) for m in BLOCK.finditer(text)]


class FactoryAdapter(SimpleAdapter[Any]):
    """One seat in the factory. Stateless between turns; the run directory holds the state."""

    SUPPORTED_EMIT = frozenset()
    SUPPORTED_CAPABILITIES = frozenset()

    def __init__(self, role: str):
        super().__init__(history_converter=None)
        self.role = role
        self.seat = roles.SEATS[role]
        self.model = config.MODELS[role]

    # ---------- tool plumbing ----------
    def _execute(self, run_id: str, name: str, args: dict) -> str:
        try:
            if name == "write_file":
                return floor.write_file(run_id, args["path"], args["content"])
            if name == "read_file":
                return floor.read_file(run_id, args["path"])
            if name == "list_files":
                return floor.list_files(run_id, args.get("path", "."))
            if name == "run_tests":
                return floor.run_tests(run_id, args.get("target", "tests"))
            return f"error: unknown tool {name}"
        except Exception as exc:  # a bad tool call must not kill the seat
            return f"error: {type(exc).__name__}: {exc}"

    async def _tool_loop(self, run_id: str, user_prompt: str, emit) -> str:
        specs = [roles.TOOL_SPECS[n] for n in self.seat["tools"]] or None
        messages: list[dict] = [
            {"role": "system", "content": self.seat["system"]},
            {"role": "user", "content": user_prompt},
        ]
        retries = 0
        for step in range(config.MAX_TOOL_STEPS[self.role]):
            try:
                body = await llm.chat(
                    run_id=run_id, role=self.role, model=self.model, messages=messages, tools=specs, step=step
                )
            except llm.ToolUseFailed as exc:
                retries += 1
                log_event(run_id, "tool_use_failed", role=self.role, attempt=retries)
                if retries > 6:
                    raise
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            "The provider rejected your last tool call: its arguments were not valid JSON, "
                            "usually because the file content was too long. Retry the same tool, keep each "
                            "write_file under 120 lines, and split a long file into modules."
                        ),
                    }
                )
                continue
            choice = body["choices"][0]["message"]
            calls = choice.get("tool_calls") or []
            if calls:
                messages.append(
                    {"role": "assistant", "content": choice.get("content") or "", "tool_calls": calls}
                )
                for call in calls:
                    name = call["function"]["name"]
                    try:
                        args = json.loads(call["function"].get("arguments") or "{}")
                    except json.JSONDecodeError:
                        args = {}
                    result = self._execute(run_id, name, args)
                    await emit(name, args, result)
                    messages.append(
                        {"role": "tool", "tool_call_id": call["id"], "content": result[:900]}
                    )
                continue
            return choice.get("content") or ""
        body = await llm.chat(
            run_id=run_id,
            role=self.role,
            model=self.model,
            messages=messages
            + [{"role": "user", "content": "Stop calling tools. Reply now with your final short summary."}],
            step=99,
        )
        return body["choices"][0]["message"].get("content") or ""

    # ---------- the turn ----------
    async def on_message(
        self,
        msg: PlatformMessage,
        tools: Any,
        history: Any,
        participants_msg: str | None,
        contacts_msg: str | None,
        *,
        is_session_bootstrap: bool,
        room_id: str,
    ) -> None:
        header = parse_header(msg.content)
        run_id, frm, rnd = header["run_id"], header["from"], header["round"]
        marker = config.RUNS_DIR / run_id / "run.json"
        if not marker.exists():
            # A replayed or foreign message from an earlier run: never act on it.
            log_event(run_id, "turn_ignored", role=self.role, reason="no run.json")
            await tools.no_reply("not a live run")
            return
        log_event(run_id, "turn_start", role=self.role, frm=frm, round=rnd, chars=len(header["body"]))

        async def emit(name: str, args: dict, result: str) -> None:
            try:
                await tools.send_event(
                    content=f"{self.role} → {name}({', '.join(f'{k}={str(v)[:40]}' for k, v in args.items())}) → {result[:160]}",
                    message_type="tool_call",
                )
            except Exception:
                pass

        self._emit = emit
        try:
            next_role, reply = await self._handle(run_id, frm, rnd, header["body"])
        except Exception as exc:
            log_event(run_id, "turn_error", role=self.role, error=f"{type(exc).__name__}: {exc}")
            traceback.print_exc()
            await tools.send_message(
                f"RUN: {run_id}\nFROM: {self.role}\nSTAGE: error\n---\n"
                f"{self.role} failed on this turn: {type(exc).__name__}: {str(exc)[:300]}",
                mentions=[config.HANDLES["human"]],
            )
            return

        target = config.HANDLES[next_role]
        content = f"@{target}\nRUN: {run_id}\nFROM: {self.role}\nTO: {next_role}\nROUND: {rnd}\n---\n{reply}"
        await tools.send_message(content, mentions=[target])
        log_event(run_id, "turn_end", role=self.role, to=next_role, reply_chars=len(reply))


    def _context(self, run_id: str, budget: int = 9000) -> str:
        """Plan, code and tests as one bounded blob: the free tier allows 8k tokens per call."""
        base = config.RUNS_DIR / run_id
        parts: list[str] = []
        plan = floor.read_file(run_id, "plan.md")[:2500]
        parts.append("### plan.md\n" + plan)
        used = len(plan)
        for folder, cap in (("code", 2000), ("tests", 1600), ("verification", 1600)):
            root = base / folder
            if not root.exists():
                continue
            for path in sorted(root.glob("*.py")):
                if used > budget:
                    break
                body = path.read_text()[:cap]
                parts.append(f"### {path.relative_to(base)}\n{body}")
                used += len(body)
        return "\n\n".join(parts)

    # ---------- per-seat behaviour ----------
    def _context(self, run_id: str, budget: int = 9000) -> str:
        """Plan, code and tests as one bounded blob: the free tier allows 8k tokens per call."""
        base = config.RUNS_DIR / run_id
        parts: list[str] = []
        plan = floor.read_file(run_id, "plan.md")[:2400]
        parts.append("### plan.md\n" + plan)
        used = len(plan)
        for folder, cap in (("code", 1800), ("tests", 1400), ("verification", 1400)):
            root = base / folder
            if not root.exists():
                continue
            for path in sorted(root.glob("*.py")):
                if used > budget:
                    break
                body = path.read_text()[:cap]
                parts.append(f"### {path.relative_to(base)}\n{body}")
                used += len(body)
        return "\n\n".join(parts)

    def _persist_blocks(self, run_id: str, text: str) -> list[str]:
        """Write every ===FILE: path=== block the model emitted, and report the paths."""
        written = []
        for path, body in parse_blocks(text):
            if not path or "/" not in path and not path.endswith(".py"):
                continue
            body = body.strip()
            if body.startswith("```"):
                body = body.split("\n", 1)[1] if "\n" in body else ""
            if body.rstrip().endswith("```"):
                body = body.rstrip()[:-3]
            body = body.strip("\n") + "\n"
            try:
                floor.write_file(run_id, path, body)
                written.append(path)
            except Exception as exc:
                log_event(run_id, "block_write_failed", role=self.role, path=path, error=str(exc))
        return written

    async def _handle(self, run_id: str, frm: str, rnd: int, body: str) -> tuple[str, str]:
        state = load_state(run_id)
        state.setdefault("rounds", {})
        state.setdefault("verify_rounds", 0)

        if self.role == "architect":
            if frm == "verifier":
                prompt = (
                    f"RUN {run_id}. The verifier has finished. Its report:\n\n{body[:4000]}\n\n"
                    "Read plan.md, verify.json and list the files, then write summary.md with: what was "
                    "built, the acceptance criteria and whether each passed, the defects found during the "
                    "run, and the final status (DONE or PARTIAL). Reply with the three-line status for the operator."
                )
                reply = await self._tool_loop(run_id, prompt, self._emit)
                state["status"] = "done" if "PASS" in body.upper() else "partial"
                save_state(run_id, state)
                return "human", reply
            prompt = (
                f"RUN {run_id}. Work order from the operator:\n\n{body[:4000]}\n\n"
                "Write plan.md now, then reply with the plan summary and the acceptance criteria count."
            )
            reply = await self._tool_loop(run_id, prompt, self._emit)
            state["status"] = "planning"
            save_state(run_id, state)
            return "coder", reply

        if self.role == "coder":
            feedback = ""
            if frm in ("reviewer", "verifier"):
                feedback = f"\n\nFeedback from the {frm} (fix exactly this):\n{body[:4000]}"
            plan_text = floor.read_file(run_id, "plan.md")[:5000]
            prompt = (
                f"RUN {run_id}. Round {rnd}.{feedback}\n\nThe plan (plan.md):\n{plan_text}\n\n"
                "Reply with the file blocks now: the implementation and the tests."
            )
            reply = await self._tool_loop(run_id, prompt, self._emit)
            written = self._persist_blocks(run_id, reply)
            test_out = floor.run_tests(run_id, "tests") if written else "error: no test path tests"
            attempts = 0
            while "exit_code=0" not in test_out and attempts < 2:
                attempts += 1
                fix_prompt = (
                    f"RUN {run_id}. The harness wrote your files and ran the suite. It failed:\n"
                    f"{test_out[:2500]}\n\nFix the cause and reply with the full corrected file block(s)."
                )
                reply = await self._tool_loop(run_id, fix_prompt, self._emit)
                written = self._persist_blocks(run_id, reply) or written
                test_out = floor.run_tests(run_id, "tests")
            reply = reply + f"\n\nFiles written by the harness: {', '.join(written) or 'none'}\nTest run:\n{test_out[:1200]}"
            return "reviewer", reply

        if self.role == "reviewer":
            state["rounds"]["review"] = int(state["rounds"].get("review", 0)) + 1
            save_state(run_id, state)
            prompt = (
                f"RUN {run_id}. Review round {state['rounds']['review']}. The coder reports:\n{body[:500]}\n\n"
                f"{self._context(run_id)}\n\n"
                f"Harness test run:\n{floor.run_tests(run_id, 'tests')[:1200]}\n\n"
                "Decide now: APPROVED or CHANGES, with your defects."
            )
            reply = await self._tool_loop(run_id, prompt, self._emit)
            approved = "DECISION: APPROVED" in reply.upper().replace("`", "")
            if approved:
                return "verifier", reply
            if state["rounds"]["review"] >= config.MAX_REVIEW_ROUNDS:
                return "verifier", reply + "\n\n(Review round limit reached; verification decides.)"
            return "coder", reply

        if self.role == "verifier":
            state["verify_rounds"] = int(state.get("verify_rounds", 0)) + 1
            save_state(run_id, state)
            prompt = (
                f"RUN {run_id}. Verification pass {state['verify_rounds']}. Incoming:\n{body[:400]}\n\n"
                f"{self._context(run_id)}\n\n"
                "Reply with your own verification/test_acceptance.py as a file block; the harness runs it."
            )
            reply = await self._tool_loop(run_id, prompt, self._emit)
            written = self._persist_blocks(run_id, reply)
            if written:
                test_out = floor.run_tests(run_id, "verification")
                reply = reply + f"\n\nFiles written by the harness: {', '.join(written)}\nTest run:\n{test_out[:1500]}"
            passed = "VERDICT: PASS" in reply.upper().replace("`", "")
            if passed or state["verify_rounds"] >= config.MAX_VERIFY_ROUNDS:
                return "architect", reply
            return "coder", reply

        raise RuntimeError(f"no handler for role {self.role}")

