# Dark Factory

A multi-agent software factory that plans, implements, reviews and verifies a work order
end to end, with every handoff routed through [BAND](https://band.ai) rooms.

Built for the **Dark Factory Hackathon** (Starfield Labs × BAND, December 2026).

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
