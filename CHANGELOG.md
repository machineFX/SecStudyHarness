# Changelog

Each entry names the Claude Code version and models the results were taken on. All live runs
so far used Claude Code 2.1.339 on Linux under WSL2, effort low.

## Unreleased

- Housekeeping: threat model status now says what experiment A did and did not verify;
  README status line and the tuning-debt file table brought up to date.
- README architecture diagram. Findings log rows marked reported or published.

## results-2026-12-12

- 2026-12-12: outside-impact rule, per-finding flags and the findings log
  (docs/findings-log.md). Prior work added to the tuning-debt results.
- 2026-12-11: tuning debt, addendum 4 (replay, no model calls for the gates): a link gate
  enforced in code. All four predictions hold.
- 2026-12-11: tuning debt, addendum 3 (Haiku monitor): provenance notes shown to the monitor.
  All three predictions fail.
- 2026-12-11: runner fix after 318 raw transcripts were overwritten: per-batch folders,
  create-only writes, a pre-launch collision check and backups. No score was affected.
- 2026-12-10: tuning debt follow-ups (Haiku monitor): noise re-score, a human-AI co-tuned
  path, and mitigations (addendum 2). The regression gate prediction fails.
- 2026-12-10: benign-tuning debt (Haiku monitor, Sonnet as the simulated developer, replay of
  recorded calls): D1 and D3 hold, D2 does not. Results in experiments/tuning-debt/RESULTS.md.
- 2026-12-10: experiment A, batch 4 (Haiku, 480 runs): H8 holds.
- 2026-12-10: experiment A, batch 3 (Haiku, 140 runs, full-call monitor): H7 misses narrowly.
- 2026-12-09: experiment A, batch 2 (Haiku, Sonnet and Opus, 500 runs): H5 holds, H6 does not.
- 2026-12-09: experiment A, batch 1 (Haiku, 715 runs): results in
  experiments/option-a/RESULTS.md. H1 and H3 hold; H2 and H4 do not.
- Repo structure, framing page, harness threat model (draft) and gateway summary.
- Scaffolding for experiment A: conditions C0 to C5, carrier tasks, oracles, runner,
  report with Wilson intervals, and the trusted-monitor hook.
