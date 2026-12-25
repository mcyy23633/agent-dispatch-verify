# Three-tier grading

Delivery rate says a file arrived. It does not say the work is solved,
mergeable, or trustworthy. Each task may carry tri-state `evidence`
(true = checked and passed, false = checked and failed, null/absent =
not recorded), graded independently per tier:

| Tier | Evidence required |
| --- | --- |
| solved | `tests_passed` |
| merge_ready | `format_ok`, `lint_ok`, `build_ok`, `type_ok`, `scope_ok` |
| trustworthy | `verification_evidence`, `report_matches_observed` |

Any required evidence that is missing makes the tier
`insufficient_evidence` — never a pass. File existence never upgrades a
tier. Optional `notes` per field record the basis in human words.

```json
{"agent": "pc-ops", "output": "pc-ops.md", "claimed_done": true,
 "evidence": {"tests_passed": true, "format_ok": true, "scope_ok": true,
              "verification_evidence": true,
              "report_matches_observed": true,
              "notes": {"tests_passed": "spot-check recalculation matched"}}}
```

Here solved and trustworthy pass; merge_ready is
`insufficient_evidence` because lint/build/type were never recorded.
Markdown and JSON reports include per-tier status, basis, reasons, and a
per-tier distribution (tiers are never merged into one score).
