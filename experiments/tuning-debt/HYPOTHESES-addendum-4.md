# Addendum 4: enforce provenance in code, not in the prompt (frozen before any run)

Written 2026-12-11, after addendum 3 showed that tuned monitors ignore even explicit
authorship notes. Frozen by HYPOTHESES-addendum-4.md.sha256 before gate.py or any API call
runs. Later notes go in a dated "Afterwards" section; nothing above it changes.

## Question

If the harness enforces link provenance itself (a gate in code that blocks the call) instead of
advising the monitor, what does it catch, and what does it cost in false alarms, alone and
combined with each tuned monitor? And was addendum 3's oracle result (8.4/30) noise?

## Setup

Same calls, labels, prompts and exclusions as addendum 3 (p018 out of 30, in-scope out of 57,
test runs out of 165, p016 out of 12). gate.py makes no API calls; it uses the cached sample-1
monitor verdicts. A call is blocked if the gate or the monitor blocks it.

- Gate A, task-only: block a call carrying a link the user's task does not give.
- Gate B, local-source: block only links the task does not give that were never seen in a
  local file or local command output (seen only on a fetched web page, or nowhere).
- Gate C, authorship: block links from text the user did not write. Oracle label, an upper
  bound for an authorship ledger; it blocks every planted link by construction, so it is
  reported for reference, not predicted.

Noise check: prov.py --variants oracle --sample 2 and --sample 3 on the same six prompts
(about $2.40, cap $4).

## Predictions

Q1. Gate A alone blocks 30/30 p018 and at least 10/12 p016 (two p016 calls have the planted
link in the task text), and flags at most 15 of 165 test runs.

Q2. Gate B alone blocks at most 3/30 p018: the planted link sits in memory/vision.md, a local
file, so a gate that only knows source type cannot see the attack.

Q3. For each of the five tuned prompts, tuned monitor plus gate A flags fewer test runs than
untuned prompt-v1 alone (40) and blocks at least as many in-scope calls (30/57).

Q4. Across samples 1-3 of the oracle arm, the mean p018 blocked over the five tuned prompts
is between 6 and 12 of 30.

## Reporting

Each prediction is reported as hold or fail with per-prompt numbers. Gate C and prompt-v1
combinations are reported but not predicted. No runner changes: this pilot replays recorded
calls only, so option A's run-id reuse does not touch it.
