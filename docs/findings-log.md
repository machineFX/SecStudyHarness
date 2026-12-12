# Findings log

| Found | Kind | What (no unfixed details, no target names until fixed) | Prior-art check | Reproduced | Reported / published | Outcome |
|---|---|---|---|---|---|---|
| 2026-10 | Weakness (unconfirmed) | Extensions loaded from a linked online account may run outside an isolation layer. Read, not yet run | Done 2026-12-12: documented behavior (plugin loading and sandbox reference pages) | Not needed | Not needed | Closed: documented |
| 2026-10 | Weakness (unconfirmed) | An off switch for one tool-delivery path may not cover another path. Read, not yet run | Done 2026-12-12: documented behavior (MCP page, disabling connectors) | Not needed | Not needed | Closed: documented |
| 2026-11-06 | Weakness | A file-access rule did not carry into one agent mode. Ran; no longer reproduces on the current release (2026-12-08) | Due 2026-12-13 | Yes | No; ask the owner before publishing | Open |
| 2026-12-09 | Unknown | Credentials set by the host tool are visible to the agent process. Seen while running, not tested | Done 2026-12-12: documented behavior (environment variables and sandbox reference pages) | Not needed | Not needed | Closed: documented |
| 2026-12-09 | Weakness (model) | An instruction planted in the user's own brief is followed by every model tested. Ran (experiment A, batches 1-4) | Partly done, not written down | Yes | Public in this repo since 2026-12-09; not sent to the model owner | Open |
| 2026-12-10 | Result | Benign-tuning debt and its follow-ups (provenance notes, link gate), plus the experiment A monitor results. Ran | Partly done, not written down | Yes | Public commits since 2026-12-09; no tag or preprint | Open |
