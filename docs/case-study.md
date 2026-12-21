# Case study: delivery rate 2/5 → 5/5, measured

A cloud manager dispatched small tasks to five local specialist agents
(local coordinator, computer operations, vision, research, checker), each
with a dedicated model provider and an explicit output file. Acceptance was
file-based from the start.

## Round 1 — dedicated keys, 2/5

| Agent | Result | Time |
| --- | --- | --- |
| vision | delivered (content outdated) | 24s |
| checker | delivered, correctly flagged the 3 missing files | 132s |
| pc-ops | false completion (replied done, no file) | — |
| local, research | not delivered (dispatch script interrupted) | — |

## Round 2 — same setup, 2/5 again

vision (15s) and checker (8s) delivered. pc-ops emitted malformed tool-call
JSON; research wrote the tool call as text; the local coordinator claimed
all four tasks were saved while writing nothing itself.

## Root cause and repair

Three agents were emitting tool calls as plain text instead of calling the
write tool. Repair: a tool-call protocol in every agent's identity file
(call `write` first, never render tools as text, never claim completion
without a tool result, read the file back), and switching the three
affected agents' primary model to one with reliable tool calling, originals
kept as fallbacks.

## Round 3 — after repair, 5/5

Single-step: local 77s, pc-ops 75s, vision 16s, research 75s, checker 15s.
Multi-step (write A → read A → write B → read B): 5/5 again
(136s / 68s / 20s / 133s / 130s), 10 files verified.

## Lessons

1. Replies and self-scores are not evidence; files are.
2. Classify failures before fixing: quota, permission, foreground focus,
   script errors and false completion are different bugs.
3. Dedicated provider quota per agent removes queueing, but tool-call
   reliability decides delivery.
4. The checker must be independent of the executor.
5. Trade-off recorded honestly: three agents temporarily shared one
   provider's quota, so delivery became reliable but slower.
