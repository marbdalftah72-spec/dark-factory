"""Central configuration for the Dark Factory."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "runs"

# One open-weight model per seat. All four run on Groq's free tier.
MODELS = {
    "architect": "openai/gpt-oss-120b",
    "coder": "openai/gpt-oss-120b",
    "reviewer": "openai/gpt-oss-120b",
    "verifier": "openai/gpt-oss-20b",
}

# Groq published list prices, USD per 1M tokens (input, output).
# Source: console.groq.com/docs/models price table, read 2026-12-21.
PRICES = {
    "openai/gpt-oss-120b": (0.33, 0.71),
    "openai/gpt-oss-20b": (0.17, 0.36),
    "qwen/qwen3.8-27b": (0.80, 4.00),
}

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MAX_TOOL_STEPS = {"architect": 6, "coder": 14, "reviewer": 8, "verifier": 8}
MAX_REVIEW_ROUNDS = 2
MAX_VERIFY_ROUNDS = 2

HANDLES = {
    "foreman": "marbdalftah72/factory-foreman",
    "architect": "marbdalftah72/factory-architect",
    "coder": "marbdalftah72/factory-coder",
    "reviewer": "marbdalftah72/factory-reviewer",
    "verifier": "marbdalftah72/factory-verifier",
    "human": "marbdalftah72",
}
ROLE_OF_HANDLE = {v.split("/")[-1]: k for k, v in HANDLES.items()}
ROLE_OF_HANDLE["marbdalftah72"] = "human"


def room_id() -> str:
    env = ROOT / "room.env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ROOM="):
                return line.split("=", 1)[1].strip()
    return os.environ.get("BAND_ROOM_ID", "")


def groq_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "")
    if key:
        return key
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("GROQ_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError("GROQ_API_KEY not set")
