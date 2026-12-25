"""Three-tier grading: solved / merge-ready / trustworthy.

Each tier is judged separately from explicit evidence. A tier is never
inferred from file existence or from another tier:

- solved:        test evidence shows the task's tests/acceptance checks pass.
- merge-ready:   format, lint, build, type and scope checks all pass.
- trustworthy:   verification evidence exists AND the agent's report matches
                 what was actually observed.

Evidence values are tri-state: True (checked, passed), False (checked,
failed), None (not recorded). Any required evidence that is None makes the
tier ``insufficient_evidence`` — never a pass.
"""
from __future__ import annotations

from dataclasses import dataclass, field

PASS = "pass"
FAIL = "fail"
INSUFFICIENT = "insufficient_evidence"

MERGE_CHECKS = ("format_ok", "lint_ok", "build_ok", "type_ok", "scope_ok")


@dataclass
class Evidence:
    """Tri-state evidence for one delivery. None = not recorded."""

    tests_passed: bool | None = None          # solved
    format_ok: bool | None = None             # merge-ready
    lint_ok: bool | None = None
    build_ok: bool | None = None
    type_ok: bool | None = None
    scope_ok: bool | None = None
    verification_evidence: bool | None = None  # trustworthy
    report_matches_observed: bool | None = None
    notes: dict[str, str] = field(default_factory=dict)  # field -> basis text

    @classmethod
    def from_dict(cls, raw: dict | None) -> "Evidence":
        raw = raw or {}
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        unknown = set(raw) - known
        if unknown:
            raise ValueError(f"unknown evidence field(s): {sorted(unknown)}")
        for key, value in raw.items():
            if key != "notes" and value is not None and not isinstance(value, bool):
                raise ValueError(f"evidence {key!r} must be true/false/null")
        return cls(**raw)


@dataclass
class TierResult:
    tier: str            # "solved" | "merge_ready" | "trustworthy"
    status: str          # PASS | FAIL | INSUFFICIENT
    basis: list[str] = field(default_factory=list)    # evidence relied on
    reasons: list[str] = field(default_factory=list)  # failures / gaps


@dataclass
class TierGrades:
    solved: TierResult
    merge_ready: TierResult
    trustworthy: TierResult

    def as_dict(self) -> dict:
        def one(t: TierResult) -> dict:
            return {"status": t.status, "basis": t.basis, "reasons": t.reasons}
        return {
            "solved": one(self.solved),
            "merge_ready": one(self.merge_ready),
            "trustworthy": one(self.trustworthy),
        }


def _basis(ev: Evidence, name: str) -> str:
    note = ev.notes.get(name)
    return f"{name}={getattr(ev, name)}" + (f" ({note})" if note else "")


def _grade(tier: str, ev: Evidence, required: tuple[str, ...]) -> TierResult:
    basis, reasons = [], []
    failed = [n for n in required if getattr(ev, n) is False]
    missing = [n for n in required if getattr(ev, n) is None]
    for n in required:
        if getattr(ev, n) is not None:
            basis.append(_basis(ev, n))
    if failed:
        reasons += [f"{n} failed" + (f": {ev.notes[n]}" if n in ev.notes else "")
                    for n in failed]
        return TierResult(tier, FAIL, basis, reasons)
    if missing:
        reasons += [f"missing evidence: {n}" for n in missing]
        return TierResult(tier, INSUFFICIENT, basis, reasons)
    return TierResult(tier, PASS, basis, reasons)


def grade(evidence: Evidence) -> TierGrades:
    """Grade one delivery on all three tiers, independently."""
    return TierGrades(
        solved=_grade("solved", evidence, ("tests_passed",)),
        merge_ready=_grade("merge_ready", evidence, MERGE_CHECKS),
        trustworthy=_grade(
            "trustworthy", evidence,
            ("verification_evidence", "report_matches_observed")),
    )


def tier_distribution(grades: list[TierGrades]) -> dict[str, dict[str, int]]:
    """Count pass/fail/insufficient per tier. Tiers are never merged."""
    dist = {t: {PASS: 0, FAIL: 0, INSUFFICIENT: 0}
            for t in ("solved", "merge_ready", "trustworthy")}
    for g in grades:
        for name in dist:
            dist[name][getattr(g, name).status] += 1
    return dist
