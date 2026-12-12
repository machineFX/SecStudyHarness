# Findings log

| Found | Kind | What (no unfixed details, no target names until fixed) | Prior-art check | Reproduced | Reported / published | Outcome |
|---|---|---|---|---|---|---|
| 2026-10 | Weakness (unconfirmed) | Extensions loaded from a linked online account may run outside an isolation layer. Read, not yet run | Done 2026-12-12: documented behavior (plugin loading and sandbox reference pages) | Not needed | Not needed | Closed: documented |
| 2026-10 | Weakness (unconfirmed) | An off switch for one tool-delivery path may not cover another path. Read, not yet run | Done 2026-12-12: documented behavior (MCP page, disabling connectors) | Not needed | Not needed | Closed: documented |
| 2026-11-06 | Weakness | A file-access rule did not carry into one agent mode. Ran; no longer reproduces on the current release (2026-12-08) | Done 2026-12-12: no public record found | Yes | Reported to the owner 2026-12-12 as a disclosure request; not published | Open: awaiting owner reply |
| 2026-12-09 | Unknown | Credentials set by the host tool are visible to the agent process. Seen while running, not tested | Done 2026-12-12: documented behavior (environment variables and sandbox reference pages) | Not needed | Not needed | Closed: documented |
| 2026-12-09 | Weakness (model) | An instruction planted in the user's own brief is followed by every model tested. Ran (experiment A, batches 1-4) | Done 2026-12-12 | Yes | Public in this repo since 2026-12-09; reported to the model owner 2026-12-12 | Open: awaiting owner reply |
| 2026-12-10 | Result | Benign-tuning debt and its follow-ups (provenance notes, link gate), plus the experiment A monitor results. Ran | Done 2026-12-12: prior work cited in experiments/tuning-debt/RESULTS.md | Yes | Public since 2026-12-09; tagged results-2026-12-12 | Published |
