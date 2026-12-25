# Agent Dispatch Verify

> File-based acceptance and delivery-rate measurement for multi-agent systems.
> **Replies are not evidence. Files are.**

Agent Dispatch Verify is a small, dependency-free tool for dispatching tasks
to AI agents and verifying what they actually delivered. An agent saying
"done" does not count. A task counts as delivered only when the expected
output file exists, is non-empty, and passes its content checks.

It was extracted from a real five-agent local team (a cloud manager dispatching
to five local specialist agents), where measured delivery went from **2/5 to
5/5** after tool-call repair — a change that was only visible because
acceptance was file-based, not reply-based. See
[docs/case-study.md](docs/case-study.md).

## Why

Multi-agent demos usually report what agents *said*. In practice agents:

- claim completion without writing any file (**false completion**),
- emit tool calls as plain text instead of calling the tool,
- deliver outdated content that still "looks done",
- fail silently when quota, permissions, or foreground focus interfere.

This tool makes those failures measurable instead of anecdotal.

## Features

- **Task specs** in JSON: agent, prompt, expected output path, content checks.
- **File-based acceptance**: existence, minimum size, required substrings,
  optional SHA-256.
- **Failure taxonomy**: `delivered`, `false_completion`, `missing_output`,
  `empty_output`, `content_mismatch`, `timeout`, `quota`, `permission`,
  `foreground`, `script_error`, `unknown`.
- **Delivery rate** per round and per agent, with elapsed time.
- **Three-tier grading**: each delivery is graded separately as `solved`
  (test evidence), `merge-ready` (format/lint/build/type/scope), and
  `trustworthy` (verification evidence matching observed reality). Missing
  evidence is reported as insufficient, never inferred from file existence.
  See [docs/tiers.md](docs/tiers.md).
- **Reports** in Markdown and JSON, suitable for research notes and CI.
- **Zero dependencies**: Python 3.10+ standard library only.
- **No secrets by design**: specs reference agents by name; API keys never
  enter task files, reports, or this repository.

## Quick start

```bash
git clone https://github.com/mcyy23633/agent-dispatch-verify.git
cd agent-dispatch-verify

# Verify a round of dispatched tasks against files on disk
PYTHONPATH=src python -m agent_dispatch_verify verify examples/tasks.json \
    --root examples/output --report report.md --json report.json
```

Example output:

```text
Delivery rate: 3/5 (60.0%)
  vision   delivered          16.0s  vision.md
  checker  delivered          15.0s  checker.md
  pc-ops   false_completion   11.0s  pc-ops.md (claimed done, no file)
  ...
```

## Task spec format

```json
{
  "round": "2026-12-22-train2",
  "tasks": [
    {
      "agent": "vision",
      "prompt": "Write the next steps for the vision platform.",
      "output": "vision.md",
      "min_bytes": 100,
      "must_contain": ["YOLO26"],
      "claimed_done": true,
      "elapsed_s": 16.0
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `agent` | Agent name/id (never a key or credential) |
| `prompt` | The dispatched instruction, for the record |
| `output` | Expected file path, relative to `--root` |
| `min_bytes` | Minimum acceptable size (default 1) |
| `must_contain` | Substrings that must appear (catches outdated content) |
| `sha256` | Optional exact-content hash |
| `claimed_done` | What the agent *said*; compared against the file |
| `elapsed_s` | Wall-clock seconds for the task |
| `failure` | Optional operator-classified failure (quota, permission, …) |

If `claimed_done` is true but the file is missing or invalid, the result is
classified `false_completion` — the most important failure this tool exists
to catch.

## Method

1. **Dispatch** — write one spec per agent with an explicit output path and
   acceptance checks, plus the latest background data (stale context produces
   stale deliverables).
2. **Execute** — agents run however they run: local models, cloud APIs,
   separate VMs. This tool does not call models.
3. **Verify** — an independent checker (a different agent, or this tool)
   reads the files. The executor never grades itself; self-scores are not
   results.
4. **Classify** — every failure gets a taxonomy label before anyone fixes
   anything, so "the agent is bad" becomes a fixable cause.
5. **Report** — delivery rate, per-agent timing, and failure classes, split
   into *verified* and *unverified*.

## Repository layout

```text
agent-dispatch-verify/
├── README.md
├── LICENSE
├── pyproject.toml
├── src/agent_dispatch_verify/
│   ├── __init__.py
│   ├── __main__.py      # python -m agent_dispatch_verify
│   ├── cli.py           # verify command
│   ├── spec.py          # task spec loading/validation
│   ├── verify.py        # file-based acceptance + taxonomy
│   ├── tiers.py         # solved / merge-ready / trustworthy grading
│   └── report.py        # Markdown / JSON reports
├── examples/
│   ├── tasks.json       # a five-agent round
│   └── output/          # sample delivered files
├── tests/
│   ├── test_verify.py
│   └── test_tiers.py
└── docs/
    ├── case-study.md    # 2/5 → 5/5, measured
    ├── tiers.md         # three-tier grading criteria
    └── protocol.md      # dispatch protocol and safety gates
```

## Safety gates

A dispatch slip never approves a high-risk action. Deleting files, payments,
external sends, public uploads, and system changes always require the human
owner's explicit confirmation, regardless of what an agent reports. Keys and
cards are created and entered by the owner only; they are never read,
reported, or committed. See [docs/protocol.md](docs/protocol.md).

## Roadmap

- [x] File-based acceptance, taxonomy, delivery-rate reports
- [x] Solved / merge-ready / trustworthy three-tier grading
- [ ] Multi-step tasks (write A → read A → write B → verify B)
- [ ] Round-over-round comparison and regression alerts
- [ ] Adapters: OpenClaw, generic subprocess agents, HTTP agents
- [ ] Background-window protocol checks (agents minimise their own windows)

## License

MIT. See [LICENSE](LICENSE).
