# Study 1, amendment 1 (2026-12-16): labeller fixed after failing its validity check

Frozen by AMENDMENT-1.md.sha256, pushed to public main before the rerun. The predictions
S1-S5, the gates and the thresholds in HYPOTHESES-study1.md do not change.

## Why

The first run (commit 07796f5) failed validity check V2: 10 of 60 audited labels were
wrong, against a limit of 6. Under the frozen plan, the first run's predictions are reported
as not testable. No gate numbers or source breakdowns from that run were opened before
or after the audit, and they won't be.

Deviation from V2's wording: Claude did the audit, at Bryton's request. It traced each value
by hand through the raw session, not with ledger.py's logic. That is less independent than
an audit by a person.

## Errors found, and fixes (each has a unit test)

| Audit finding | Rows | Fix |
| --- | --- | --- |
| Windows paths weren't split at backslashes when run in WSL, so files the user named counted as ordinary local files | 5 | Paths are split at both slashes before matching against user turns |
| A subagent's brief and a relayed message counted as typed user turns | 2 | A sidechain's first prompt and messages with relay markers get a new source, agent_brief |
| Words after "install" (for example "or") read as packages | 2 | Stop-word list, minimum length 2, cut at comments and redirects |
| Harness-injected text (system reminders, meta turns) was skipped, so values from it looked generated | 1 | New source, injected |
| (not counted) Template fragments such as https://$ counted as links | - | A URL needs a valid host |
| (not counted) A URL in a curl command counted as a package index | - | On the command line, only explicit index and registry flags count |
| (not counted) One subagent write gave 13 of 60 audit rows | - | Values are de-duplicated within a call. The audit takes at most 1 value per call and 3 per session |
| (not counted) The script printed gate counts to the console, which could unseal them before the audit | - | The console now shows only the validity counts |

## New sources and gates

agent_brief and injected are allowed by no gate, because neither is the user's own text.
Each is reported on its own so readers can see how much they move the numbers.

## Kept as frozen, flagged for the write-up

A file read through Bash (`cat`) is labelled command, not local_file or user_file. A URL the
agent typed that a later command printed back is labelled command. These follow the frozen
definitions. They make ledger_local look better than a strict reading would and leave the
other gates unaffected.

## Rerun

Main data: the run without scripted test folders (Bryton's choice, 2026-12-16). The as-written
run is a robustness check. Fresh audit of 60 values with seed 20261217 under the new
sampling rule. Same V2 rule: 6 or fewer wrong, or the predictions are not testable. V3 now
means all 17 unit tests pass.
