# FACTORY.md — Dark Factory

A lights-out software factory. A work order goes in; a plan, code, a review and an
independent verification come out, with every handoff carried through **BAND** rooms.

## The line

| Seat | BAND agent | Model (open-weight) | Job |
|---|---|---|---|
| Foreman | `@marbdalftah72/factory-foreman` | none (intake script) | Takes the work order from the operator and opens a run |
| Architect | `@marbdalftah72/factory-architect` | `openai/gpt-oss-120b` | Writes `plan.md`: files, contract, edge cases, numbered acceptance criteria |
| Coder | `@marbdalftah72/factory-coder` | `openai/gpt-oss-120b` | Implements `code/` + `tests/`, runs pytest, iterates |
| Reviewer | `@marbdalftah72/factory-reviewer` | `openai/gpt-oss-120b` | Adversarial review of the code and the tests, runs the suite itself |
| Verifier | `@marbdalftah72/factory-verifier` | `openai/gpt-oss-20b` | Writes its **own** acceptance test from the plan and runs the CLI as a user |

Five agents, four model seats, one room. Each agent is its own process, its own BAND
identity and API key, its own model call, and its own tool access.

## How work moves

```
operator ──work order──► Foreman ──► Architect ──plan──► Coder ──code──► Reviewer
                                        ▲                                  │
                                        │ PASS                        CHANGES
                                        │                                  ▼
                                    Verifier ◄──────── code + review ──── Coder
                                        │
                                    FAIL└──► Coder
```

Every message carries a header the factory parses deterministically:

```
@<handle>
RUN: r-0005
FROM: architect
TO: coder
ROUND: 1
---
<body>
```

BAND delivers a message only to the agents it mentions, so a handoff *is* the mention.
Agents never share a runtime: they share a run directory on disk and the room.

## Guardrails that are actually enforced

- **`run.json` gate.** A message whose `RUN:` has no `run.json` on disk is ignored
  (`turn_ignored`), so a replayed or foreign message can never start work. This exists
  because a replayed message did exactly that on the first attempt (see below).
- **Filesystem sandbox.** Every tool path is resolved against `runs/<run_id>/`; a path
  that escapes it is refused.
- **Real tests only.** `run_tests` shells out to `pytest` in the run directory and
  returns `exit_code` plus raw output. No agent can claim a pass it did not see.
- **Bounded loops.** Review and verification rounds are capped (`MAX_REVIEW_ROUNDS`,
  `MAX_VERIFY_ROUNDS`); the architect closes the run either way with DONE or PARTIAL.

## The ledger

Every model call appends one JSONL line to `runs/<run_id>/metrics.jsonl`:
role, model, step, `prompt_tokens`, `completion_tokens`, `latency_ms`, `cost_usd`.
Every tool call appends its own line. `python -m factory.report <run_id>` turns the
ledger into the numbers the presentation quotes.

Cost is computed from Groq's published per-1M-token prices (read from
`console.groq.com/docs/models` on 21 Dec 2026): `gpt-oss-120b` $0.33 in / $0.71 out,
`gpt-oss-20b` $0.17 in / $0.36 out, `qwen3.8-27b` $0.80 in / $4.00 out. Actual spend
on the free tier is $0; the ledger records the list-price equivalent so the number is
comparable to a paid deployment.

## Defects the factory caught in itself

These are real, from the ledger and the room, in the order they happened.

1. **Replayed message, phantom run.** On the second attempt the coder received a
   message left over from a killed run, parsed `RUN: unknown`, found no `plan.md`, and
   invented its own plan for a word-frequency counter. Fixed by the `run.json` gate.
2. **Mention prefix broke the header.** BAND prepends the mention to the first line
   when the content does not already contain it, so `^RUN:` stopped matching and the
   whole run id became `unknown`. Fixed by sending the mention on its own line and by
   parsing the header anywhere in the message.
3. **Oversized tool argument.** `gpt-oss-120b` produced a `write_file` call whose
   arguments were not valid JSON (a file too long for one generation); Groq returned
   HTTP 400 `tool_use_failed` and the turn died. Fixed by catching it, telling the
   model to keep files under 120 lines and split modules, and retrying.
4. **Rate limits, measured.** `qwen3.8-27b` on the free tier returned **22 HTTP 429s
   inside a single coder turn**, ~19 s of backoff between steps. The coder seat was
   moved to `gpt-oss-120b` (1,000 RPM on the same free tier) and the same turn dropped
   to a few seconds per step.
5. **Reviewer rejected the first submission.** See the presentation for the exact
   finding; the reviewer runs the suite itself and refused a green run it could not
   reproduce.

## Running it

```bash
uv sync
cp agent_config.yaml.example agent_config.yaml   # agent ids + keys from app.band.ai
echo GROQ_API_KEY=... > .env
uv run python -m factory.run_all --spec-file specs/wo-001.txt --run-id r-0001
uv run python -m factory.report r-0001
```

## Layout

```
factory/          the seats: config, llm client, tools, roles, adapter, runner, report
specs/            work orders
runs/<run_id>/    plan.md, code/, tests/, verification/, metrics.jsonl, state.json, run.json
```

`agent_config.yaml` and `.env` are never committed.
