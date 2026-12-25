"""Task spec loading and validation. Specs never contain credentials."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

FAILURE_CLASSES = {
    "delivered", "false_completion", "missing_output", "empty_output",
    "content_mismatch", "timeout", "quota", "permission", "foreground",
    "script_error", "unknown",
}
_FORBIDDEN_KEYS = {"api_key", "apikey", "token", "secret", "password", "key"}


@dataclass
class Task:
    agent: str
    output: str
    prompt: str = ""
    min_bytes: int = 1
    must_contain: list[str] = field(default_factory=list)
    sha256: str | None = None
    claimed_done: bool = False
    elapsed_s: float | None = None
    failure: str | None = None
    evidence: dict | None = None  # tri-state tier evidence, see tiers.py


@dataclass
class Round:
    name: str
    tasks: list[Task]


def load_spec(path: str | Path) -> Round:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    tasks = []
    for raw in data.get("tasks", []):
        bad = _FORBIDDEN_KEYS & {k.lower() for k in raw}
        if bad:
            raise ValueError(f"task for {raw.get('agent')!r} contains forbidden key(s): {sorted(bad)}")
        if raw.get("failure") and raw["failure"] not in FAILURE_CLASSES:
            raise ValueError(f"unknown failure class: {raw['failure']!r}")
        tasks.append(Task(
            agent=raw["agent"], output=raw["output"],
            prompt=raw.get("prompt", ""), min_bytes=int(raw.get("min_bytes", 1)),
            must_contain=list(raw.get("must_contain", [])),
            sha256=raw.get("sha256"), claimed_done=bool(raw.get("claimed_done", False)),
            elapsed_s=raw.get("elapsed_s"), failure=raw.get("failure"),
            evidence=raw.get("evidence"),
        ))
    if not tasks:
        raise ValueError("spec contains no tasks")
    return Round(name=data.get("round", "unnamed"), tasks=tasks)
