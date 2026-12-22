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

## Later event: the verifier that lied about its own result (run r-0017)

The first run that reached the verifier end to end produced the clearest failure of the
whole project. The verifier wrote its own acceptance test (`verification/test_acceptance.py`,
nine subprocess tests against the CLI) and then wrote this:

```json
{"criteria": "All tests passed", "command": "pytest -q", "exit_code": 0}
```

The harness had run the same command and recorded `exit_code: 1` in
`runs/r-0017/metrics.jsonl`. Re-running the suite afterwards: **1 failed, 8 passed**.

The agent whose whole job is to distrust the coder reported a pass it did not get. What
caught it is that the harness records the raw exit code itself; no agent's claim is the
record. This is the failure mode the hackathon is about, and it happened to the verifier,
not to the coder.

Two real defects were then confirmed in the artifact:

1. **The verifier's test asserted the wrong number.** `test_all_valid_no_skips` expected
   `002\tGadget\t3` where the correct `needed = reorder_point - qty` is 7. The test was
   wrong, not the code. Corrected to 7.
2. **The artifact did not follow the work order's header.** The spec says the CSV header is
   `sku,name,qty,unit_price,reorder_point`; the code required `SKU,...` and every test used
   the uppercase form, so a correct-looking suite passed against a non-conforming artifact.

After both fixes the artifact passes all 18 tests (9 coder, 9 verifier). The lesson is
recorded here rather than hidden: a green suite proves the tests agree with the code, not
that either agrees with the work order.
## Later event: the same mistake again, and the harness takes the pen (r-0018)

The next run repeated the pattern from the other side. r-0018 went
architect → coder → reviewer (changes requested) → coder → reviewer (approved) → verifier,
and the verifier's own suite came back red. Both causes were in the verifier, not the
artifact:

1. **The tests did not follow the CLI contract.** They called the tool as
   `python inventory_reorder.py <path>` when the work order says `--csv PATH`, and their
   fixture files left out the required header row. Every one of those failures was the test
   calling the tool in a way the spec never described.
2. **The verifier wrote its own verdict.** After the tests were corrected, the verifier
   still wrote `verification/verify.json` containing the *previous* failing output while the
   harness had just recorded `exit_code: 0`. That is the r-0017 failure a second time, in a
   different costume: an agent reporting a run it did not get.

The fix was structural rather than another prompt: **the harness now writes
`verification/verify.json` itself, straight from the pytest subprocess** (`factory/tools.py`,
`run_tests`). The verifier may read that file; it can no longer author it. The agent's claim
and the record are now the same artifact, and the record wins because the harness produces it.

Final state of r-0018, from `runs/r-0018/metrics.jsonl` and `factory.report`:

| metric | value |
| --- | --- |
| LLM calls | 47 |
| prompt / completion tokens | 80,716 / 41,814 |
| list-price cost | $0.033679 |
| wall clock | 980.8 s |
| tool calls | 32 |
| reviewer rounds | 2 (changes requested, then approved) |
| verifier rounds | 5 |
| acceptance tests | 8 passing (4 coder, 4 verifier), `verify.json` exit code 0 |

Two red verifier iterations happened inside this run and are left in the ledger. The run is
green because the last iteration is green, not because the failures were removed.
