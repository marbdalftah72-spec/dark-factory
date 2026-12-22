"""The factory floor: sandboxed file writes and a real pytest runner, scoped to one run directory."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from .metrics import log_event, run_dir

MAX_BYTES = 200_000


def _resolve(run_id: str, rel: str) -> Path:
    base = run_dir(run_id).resolve()
    target = (base / rel).resolve()
    if not str(target).startswith(str(base)):
        raise ValueError(f"path escapes the run directory: {rel}")
    return target


def write_file(run_id: str, rel: str, content: str) -> str:
    if len(content.encode()) > MAX_BYTES:
        return f"refused: content larger than {MAX_BYTES} bytes"
    path = _resolve(run_id, rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    log_event(run_id, "tool", tool="write_file", path=rel, bytes=len(content.encode()))
    return f"wrote {rel} ({len(content.encode())} bytes)"


def read_file(run_id: str, rel: str) -> str:
    path = _resolve(run_id, rel)
    if not path.exists():
        return f"error: {rel} does not exist"
    return path.read_text()[:MAX_BYTES]


def list_files(run_id: str, rel: str = ".") -> str:
    path = _resolve(run_id, rel)
    if not path.exists():
        return f"error: {rel} does not exist"
    out = []
    for p in sorted(path.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and ".venv" not in p.parts:
            out.append(str(p.relative_to(run_dir(run_id))) + f" ({p.stat().st_size}b)")
    return "\n".join(out[:200]) or "(empty)"


def run_tests(run_id: str, target: str = "tests") -> str:
    """Run pytest inside the run directory with the project interpreter."""
    base = run_dir(run_id).resolve()
    if not (base / target).exists():
        return f"error: no test path {target}"
    cmd = [sys.executable, "-m", "pytest", "-q", target, "--no-header", "-x"]
    started = __import__("time").time()
    try:
        proc = subprocess.run(cmd, cwd=base, capture_output=True, text=True, timeout=120)
        out = (proc.stdout + proc.stderr)[-4000:]
        code = proc.returncode
    except subprocess.TimeoutExpired:
        out, code = "pytest timed out after 120s", 124
    dur = int((__import__("time").time() - started) * 1000)
    log_event(run_id, "tool", tool="run_tests", target=target, exit_code=code, duration_ms=dur)
    if target == "verification":
        # The harness owns verify.json: it is the real pytest output, never a model's retelling.
        (base / "verification" / "verify.json").write_text(
            json.dumps({"command": "pytest -q " + target, "exit_code": code, "output": out}, indent=2)
        )
    return f"exit_code={code}\n{out}"
