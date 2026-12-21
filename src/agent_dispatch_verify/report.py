"""Markdown and JSON delivery reports."""
from __future__ import annotations

import json
from dataclasses import asdict

from .verify import Result, delivery_rate


def to_json(round_name: str, results: list[Result]) -> str:
    done, total, pct = delivery_rate(results)
    return json.dumps({
        "round": round_name, "delivered": done, "total": total,
        "delivery_rate_pct": round(pct, 1),
        "results": [asdict(r) for r in results],
    }, ensure_ascii=False, indent=2)


def to_markdown(round_name: str, results: list[Result]) -> str:
    done, total, pct = delivery_rate(results)
    lines = [
        f"# Delivery report: {round_name}", "",
        f"**Delivery rate: {done}/{total} ({pct:.1f}%)** — file-based acceptance.", "",
        "| Agent | Status | Time | Output | Detail |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in results:
        t = f"{r.elapsed_s:.0f}s" if r.elapsed_s is not None else "—"
        lines.append(f"| {r.agent} | {r.status} | {t} | `{r.output}` | {r.detail} |")
    lines += ["", "Verified = file exists and passed checks. "
              "Agent replies and self-scores are not evidence."]
    return "\n".join(lines) + "\n"


def to_text(results: list[Result]) -> str:
    done, total, pct = delivery_rate(results)
    lines = [f"Delivery rate: {done}/{total} ({pct:.1f}%)"]
    for r in results:
        t = f"{r.elapsed_s:5.1f}s" if r.elapsed_s is not None else "     —"
        lines.append(f"  {r.agent:<12} {r.status:<18} {t}  {r.output} ({r.detail})")
    return "\n".join(lines)
