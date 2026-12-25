"""Markdown and JSON delivery reports."""
from __future__ import annotations

import json
from dataclasses import asdict

from .tiers import tier_distribution
from .verify import Result, delivery_rate


def to_json(round_name: str, results: list[Result]) -> str:
    done, total, pct = delivery_rate(results)
    rows = []
    for r in results:
        row = {k: v for k, v in asdict(r).items() if k != "tiers"}
        row["tiers"] = r.tiers.as_dict() if r.tiers else None
        rows.append(row)
    grades = [r.tiers for r in results if r.tiers]
    return json.dumps({
        "round": round_name, "delivered": done, "total": total,
        "delivery_rate_pct": round(pct, 1),
        "tier_distribution": tier_distribution(grades) if grades else None,
        "results": rows,
    }, ensure_ascii=False, indent=2)


def to_markdown(round_name: str, results: list[Result]) -> str:
    done, total, pct = delivery_rate(results)
    lines = [
        f"# Delivery report: {round_name}", "",
        f"**Delivery rate: {done}/{total} ({pct:.1f}%)** — file-based acceptance.", "",
        "| Agent | Status | Solved | Merge-ready | Trustworthy | Time | Output | Detail |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results:
        t = f"{r.elapsed_s:.0f}s" if r.elapsed_s is not None else "—"
        tiers = ([r.tiers.solved.status, r.tiers.merge_ready.status,
                  r.tiers.trustworthy.status] if r.tiers else ["—"] * 3)
        lines.append(f"| {r.agent} | {r.status} | {tiers[0]} | {tiers[1]} | "
                     f"{tiers[2]} | {t} | `{r.output}` | {r.detail} |")
    grades = [r.tiers for r in results if r.tiers]
    if grades:
        dist = tier_distribution(grades)
        lines += ["", "Tier distribution (pass / fail / insufficient evidence):"]
        for name in ("solved", "merge_ready", "trustworthy"):
            d = dist[name]
            lines.append(f"- {name}: {d['pass']} / {d['fail']} / "
                         f"{d['insufficient_evidence']}")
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
