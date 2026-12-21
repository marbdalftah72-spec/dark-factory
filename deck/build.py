import json, subprocess, sys, html, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from factory.report import build as report

RUN = "r-0005"
r = report(RUN)
roles = ["architect", "coder", "reviewer", "verifier"]
pr = r["per_role"]

def row(role):
    d = pr.get(role)
    if not d:
        return f"<tr><td>{role}</td><td>gpt-oss-20b</td><td>0</td><td>0</td><td>0</td><td>$0.0000</td></tr>"
    return (f"<tr><td>{role}</td><td>{d['model'].split('/')[-1]}</td><td>{d['calls']}</td>"
            f"<td>{d['prompt_tokens']:,}</td><td>{d['completion_tokens']:,}</td>"
            f"<td>${d['cost_usd']:.4f}</td></tr>")

rows = "\n".join(row(x) for x in roles)

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family: 'DejaVu Sans', Arial, sans-serif; background:#0b0d10; color:#e8eaed; }
.slide { width:1280px; height:720px; padding:52px 64px 86px; page-break-after:always; position:relative; background:#0b0d10; }
.slide:last-child { page-break-after:auto; }
h1 { font-size:54px; margin:0 0 10px; letter-spacing:-1px; }
h2 { font-size:34px; margin:0 0 18px; color:#8ab4f8; letter-spacing:-0.5px; }
h3 { font-size:20px; margin:0 0 6px; color:#9aa0a6; font-weight:500; text-transform:uppercase; letter-spacing:1px;}
p, li { font-size:20px; line-height:1.45; color:#dadce0; }
.small { font-size:15px; color:#9aa0a6; }
.kicker { font-size:16px; letter-spacing:3px; color:#5f6368; text-transform:uppercase; margin-bottom:18px;}
.grid { display:grid; grid-template-columns:1fr 1fr; gap:28px; }
.card { background:#14171c; border:1px solid #232830; border-radius:14px; padding:18px 22px; }
.mono { font-family:'DejaVu Sans Mono', monospace; font-size:15px; line-height:1.5; color:#c8cdd2; white-space:pre-wrap; }
table { width:100%; border-collapse:collapse; font-size:17px; }
th { text-align:left; color:#9aa0a6; font-weight:500; border-bottom:1px solid #2a2f37; padding:8px 10px; }
td { padding:8px 10px; border-bottom:1px solid #1c2026; }
.num { color:#8ab4f8; font-weight:700; }
.big { font-size:40px; color:#8ab4f8; font-weight:700; }
.foot { position:absolute; bottom:20px; left:64px; right:64px; display:flex; justify-content:space-between; font-size:14px; color:#5f6368;}
.pill { display:inline-block; padding:4px 12px; border-radius:999px; background:#1d2b1f; color:#81c995; font-size:15px; margin-right:8px;}
.pill.bad { background:#2b1d1d; color:#f28b82; }
.quote { border-left:3px solid #f28b82; padding-left:18px; }
"""

def slide(inner, n, title):
    return f"""<div class="slide">{inner}<div class="foot"><span>Dark Factory · {title}</span><span>{n}</span></div></div>"""

s = []
s.append(slide(f"""
<div class="kicker">Dark Factory Hackathon · Starfield Labs × BAND</div>
<h1>Dark Factory</h1>
<p style="font-size:26px;color:#8ab4f8;margin:6px 0 28px">A lights-out software factory: a work order in, reviewed and verified code out.</p>
<div class="grid">
  <div class="card"><h3>What it is</h3><p>Five agents in one BAND room. The architect plans, the coder implements, the reviewer attacks the code, the verifier writes its own acceptance test. No human in the loop.</p></div>
  <div class="card"><h3>Built with</h3><p>BAND (Python SDK 9.3.0) for every handoff · open-weight models on Groq · real pytest execution · a JSONL token ledger for every call.</p></div>
</div>
<p class="small" style="margin-top:26px">Ammar Abdelfattah · github.com/marbdalftah72-spec/dark-factory</p>
""", 1, "title"))

s.append(slide(f"""
<h2>The line</h2>
<div class="grid">
  <div class="card"><h3>1 · Foreman</h3><p>Takes the work order, opens the run, mentions the architect.</p></div>
  <div class="card"><h3>2 · Architect</h3><p>Writes <span class="mono">plan.md</span>: files, CLI contract, error behaviour, numbered acceptance criteria.</p></div>
  <div class="card"><h3>3 · Coder</h3><p>Implements <span class="mono">code/</span> and <span class="mono">tests/</span>, runs pytest, iterates on real output.</p></div>
  <div class="card"><h3>4 · Reviewer</h3><p>Runs the suite itself, hunts false greens, writes defects, approves or sends back.</p></div>
  <div class="card"><h3>5 · Verifier</h3><p>Writes its own acceptance test from the plan, drives the CLI as a user, reports PASS/FAIL.</p></div>
  <div class="card"><h3>Routing</h3><p>BAND delivers a message only to the agents it mentions. The mention <em>is</em> the handoff; agents never share a runtime.</p></div>
</div>
""", 2, "design"))

s.append(slide(f"""
<h2>The protocol</h2>
<div class="grid">
<div class="card"><h3>Message header</h3><div class="mono">@marbdalftah72/factory-coder
RUN: r-0005
FROM: architect
TO: coder
ROUND: 1
---
&lt;body&gt;</div></div>
<div class="card"><h3>Guardrails</h3>
<p><span class="pill">run.json gate</span>a message whose run has no <span class="mono">run.json</span> is ignored</p>
<p><span class="pill">sandbox</span>every tool path resolves inside <span class="mono">runs/&lt;id&gt;/</span></p>
<p><span class="pill">real tests</span>pytest exit code + raw output, no self-reported passes</p>
<p><span class="pill">bounded</span>review and verify rounds are capped; the architect closes DONE or PARTIAL</p>
</div></div>
""", 3, "protocol"))

s.append(slide(f"""
<h2>What the run cost</h2>
<table>
<tr><th>Seat</th><th>Model</th><th>Calls</th><th>Prompt tok</th><th>Completion tok</th><th>Cost</th></tr>
{rows}
<tr><td><b>total</b></td><td></td><td class="num">{r['llm_calls']}</td><td class="num">{r['prompt_tokens']:,}</td><td class="num">{r['completion_tokens']:,}</td><td class="num">${r['cost_usd_list_price']:.4f}</td></tr>
</table>
<div class="grid" style="margin-top:26px">
<div class="card"><div class="big">{r['wall_seconds']:.0f}s</div><p class="small">wall clock, work order to last turn</p></div>
<div class="card"><div class="big">{r['model_seconds']:.1f}s</div><p class="small">inside model calls</p></div>
<div class="card"><div class="big">{r['tool_calls']}</div><p class="small">tool calls (file writes, pytest runs)</p></div>
<div class="card"><div class="big">$0.00</div><p class="small">actual spend (Groq free tier) · ${r['cost_usd_list_price']:.4f} at published list price</p></div>
</div>
<p class="small" style="margin-top:16px">Source: runs/{RUN}/metrics.jsonl · list prices from console.groq.com/docs/models, read 21 Dec 2026.</p>
""", 4, "cost"))

s.append(slide(f"""
<h2>The bad result it caught</h2>
<div class="card quote">
<p class="small" style="margin-bottom:10px">Reviewer → Coder, round 1, verbatim from the BAND room:</p>
<div class="mono" style="color:#f28b82">DEFECT 1: inventory_reorder.py: row validation treats empty string fields as missing, causing valid rows with an empty name (or other non-numeric) fields to be skipped.
Plan requirement: a row is skipped only when a field is missing (fewer than 5 columns) or when numeric fields cannot be parsed or qty is negative. An empty string in a non-numeric column is a valid value and should not be counted as a skipped row.
Fix: change the row-validation logic to only consider a row missing when len(row) != 5. Remove the any(field == '' for field in row) check, or restrict it to the numeric fields after stripping whitespace.
DECISION: CHANGES</div>
</div>
<p style="margin-top:22px">The coder had reported <span class="mono">exit code 0, 7 tests passed</span>. The reviewer reproduced the green suite and still refused it: the tests asserted the coder's own wrong rule. That is the failure mode a single agent cannot catch about itself.</p>
""", 5, "defect"))

s.append(slide(f"""
<h2>Defects the factory caught in itself</h2>
<div class="grid">
<div class="card"><h3>1 · Replayed message, phantom run</h3><p>A leftover message from a killed run made the coder parse <span class="mono">RUN: unknown</span> and invent its own plan. Fixed with the <span class="mono">run.json</span> gate.</p></div>
<div class="card"><h3>2 · Mention prefix broke the header</h3><p>BAND prepends the mention to the first line, so <span class="mono">^RUN:</span> stopped matching. Fixed: mention on its own line, tolerant parser.</p></div>
<div class="card"><h3>3 · Oversized tool argument</h3><p>gpt-oss-120b emitted a <span class="mono">write_file</span> call with invalid JSON; Groq returned HTTP 400 <span class="mono">tool_use_failed</span> and the turn died. Fixed with a retry that caps file size.</p></div>
<div class="card"><h3>4 · Rate limits, measured</h3><p>qwen3.8-27b returned <b>22 HTTP 429s in one coder turn</b> (~19 s backoff per step). The seat moved to gpt-oss-120b, 1,000 RPM on the same free tier.</p></div>
</div>
""", 6, "defects"))

s.append(slide(f"""
<h2>Stage reached</h2>
<div class="grid">
<div class="card"><h3>Working</h3>
<p><span class="pill">plan</span><span class="pill">code</span><span class="pill">review</span><span class="pill">revision loop</span></p>
<p>Four agents connected as separate BAND identities, real tool execution, a ledger for every call, and a review that rejected a green-but-wrong submission with a precise, actionable defect.</p></div>
<div class="card"><h3>Not yet closed</h3>
<p><span class="pill bad">verification</span><span class="pill bad">architect summary</span></p>
<p>Run {RUN} ended in the coder's revision loop: the coder kept rewriting the file instead of fixing the single defect, and burned its step budget. The verifier never ran in this run. Fix in flight: state the defect count in the handoff and forbid rewriting a file unless a test failed.</p></div>
</div>
<p class="small" style="margin-top:24px">Every number on these slides comes from runs/{RUN}/metrics.jsonl and the BAND room timeline. Nothing here is projected.</p>
""", 7, "stage"))

html_doc = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(s)}</body></html>"
open("deck/deck.html","w").write(html_doc)
print("html written", len(html_doc))
