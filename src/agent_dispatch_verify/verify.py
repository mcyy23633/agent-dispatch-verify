"""File-based acceptance: replies are not evidence, files are."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from .spec import Round, Task
from .tiers import Evidence, TierGrades, grade


@dataclass
class Result:
    agent: str
    output: str
    status: str  # a FAILURE_CLASSES value; "delivered" means accepted
    detail: str = ""
    size: int | None = None
    elapsed_s: float | None = None
    tiers: TierGrades | None = None

    @property
    def delivered(self) -> bool:
        return self.status == "delivered"


def verify_task(task: Task, root: Path) -> Result:
    result = _verify_file(task, root)
    # Tier grading uses only recorded evidence; file existence alone
    # never upgrades any tier.
    result.tiers = grade(Evidence.from_dict(task.evidence))
    return result


def _verify_file(task: Task, root: Path) -> Result:
    path = root / task.output
    base = dict(agent=task.agent, output=task.output, elapsed_s=task.elapsed_s)

    def fail(status: str, detail: str, size: int | None = None) -> Result:
        # A claimed completion with no valid file is false completion,
        # whatever the underlying cause.
        if task.claimed_done and status in {"missing_output", "empty_output", "content_mismatch"}:
            return Result(status="false_completion",
                          detail=f"claimed done, but {detail}", size=size, **base)
        return Result(status=status, detail=detail, size=size, **base)

    if not path.is_file():
        if task.failure:
            return Result(status=task.failure, detail="no output file", **base)
        return fail("missing_output", "no output file")
    data = path.read_bytes()
    if len(data) < max(1, task.min_bytes):
        return fail("empty_output", f"{len(data)} bytes < {task.min_bytes}", len(data))
    if task.sha256 and hashlib.sha256(data).hexdigest() != task.sha256.lower():
        return fail("content_mismatch", "sha256 mismatch", len(data))
    text = data.decode("utf-8", errors="replace")
    missing = [s for s in task.must_contain if s not in text]
    if missing:
        return fail("content_mismatch", f"missing required text: {missing}", len(data))
    return Result(status="delivered", detail="file verified", size=len(data), **base)


def verify_round(round_: Round, root: str | Path) -> list[Result]:
    root = Path(root)
    return [verify_task(t, root) for t in round_.tasks]


def delivery_rate(results: list[Result]) -> tuple[int, int, float]:
    done = sum(r.delivered for r in results)
    total = len(results)
    return done, total, (100.0 * done / total if total else 0.0)
