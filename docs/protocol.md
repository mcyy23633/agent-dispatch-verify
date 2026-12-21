# Dispatch protocol

Plain words: the manager assigns, specialists execute, an independent
checker sends bad work back. The human owner decides.

## Roles

| Role | Responsibility |
| --- | --- |
| Human owner | Final decisions and confirmations |
| Manager | Split work into verifiable tasks, dispatch, audit, merge, report |
| Local coordinator | Entry point, offline fallback, takes over failed tasks |
| Specialists | One domain each; leaf nodes, cannot dispatch to each other |
| Checker | Independent file-based verification; never grades its own work |

## Dispatch slip

Every task carries: agent, prompt with the latest background data, explicit
output path, acceptance checks (`min_bytes`, `must_contain`), and a time
budget. Stale context produces stale deliverables, so freshness is part of
the slip.

## Acceptance

- Completion = the file exists and passes checks. Replies are reference only.
- `claimed_done` with no valid file is classified `false_completion`.
- Reports split **verified** from **unverified**; self-scores never count.
- Failures are classified (quota / permission / foreground / script /
  content) before any fix is attempted.

## Fallback routing

When a cloud agent cannot finish (model error, quota exhausted, provider
verification pending, timeout, capability limit), the task, progress,
failure reason and evidence paths hand off to the local coordinator running
a local model. Every agent keeps a fallback model; the local model is last.

## Background-window rule

Agents work in the background and minimise their own windows. Unless the
human owner opens a window themselves, agent windows stay minimised and
never steal foreground focus. Dispatch goes through files/APIs, not windows.

## Safety gates

A dispatch slip never approves a high-risk action. Deleting files, payments
or purchases, external sends, public uploads and system changes always
require the human owner's explicit confirmation. Prompt guardrails are not
a hard block, so the gate lives in the process: specialists stop and report.

Credentials are created, copied and verified by the owner only. They are
never read, reported, logged, or committed; task specs reject credential
fields, shared folders carry task files only, and VMs hold no keys.
