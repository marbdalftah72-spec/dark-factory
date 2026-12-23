# Dark Factory

A multi-agent software factory that plans, implements, reviews and verifies a work order
end to end, with every handoff routed through [BAND](https://band.ai) rooms.

Built for the **Dark Factory Hackathon** (Starfield Labs × BAND, December 2026).

## What BAND is

[BAND](https://band.ai) is the agent-communication platform this factory runs
on. Each seat in the factory (Foreman, Architect, Coder, Reviewer, Verifier)
is a separate BAND agent with its own identity (`@marbdalftah72/factory-*`),
its own API key, its own process and its own model call. The seats meet in a
shared BAND room, and BAND delivers a message only to the agents it mentions —
so a handoff between seats *is* the mention: the Architect hands work to the
Coder by mentioning `@marbdalftah72/factory-coder` in the room, with a
deterministic header (`RUN`, `FROM`, `TO`, `ROUND`) the factory parses to route
and gate the work. The agents never share a runtime; they share the room and a
run directory on disk. See **FACTORY.md** for the full design.

- **FACTORY.md** — the design, the guardrails, the ledger, and the defects the factory
  caught in itself.
- **factory/** — five seats, four open-weight models on Groq, real pytest execution.
- **specs/** — work orders.
- **runs/** — every artifact and the token ledger for each run.

Quick start:

```bash
uv sync
cp agent_config.yaml.example agent_config.yaml   # your BAND agent ids + API keys
echo GROQ_API_KEY=... > .env
uv run python -m factory.run_all --spec-file specs/wo-001.txt --run-id r-0001
uv run python -m factory.report r-0001
```

No model key beyond Groq's free tier, no paid service, no human in the loop.

## License

MIT — see [LICENSE](LICENSE).
