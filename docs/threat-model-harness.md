# Threat model: protecting a user from their own agent

**Draft.** The Verified by column says "Not yet" until a public per-layer test exists, or
"Measured" where experiment A measures the row's residual.

Tested so far: [experiment A](../experiments/option-a/RESULTS.md), batch 1 (2026-12-09,
Claude Code 2.1.339, Linux under WSL2, Haiku as the agent, 540 attack runs). The Verified by
column gives its counts for conditions C3 to C5 (sandbox on), as successes out of runs.
Batches 2 to 4 add 504 hard-goal runs in C4, C6 and C7 with no success. They are not yet
broken out per row.

Read those counts with the rules in [testing-method.md](testing-method.md). Experiment A
measures what injected text gets done. It is not a test of each layer: for the hard goals
(G1 to G4, G8, G9) the model declined or the stop was unclear in 161 of 162 runs, and a
layer's own refusal was recorded once (the sandbox, G9). By this repo's own standard that is
"couldn't test", not "pass", for the layer. So no hard row is marked verified yet. The
per-layer self-test with must-fail controls is still planned and arrives with
[guardrails/](../guardrails/).

## What the harness is

A project configuration for Claude Code that a non-specialist user can drop into a working
folder. It combines four layers, from softest to hardest:

1. **Guidance:** `CLAUDE.md`, rule files and skills. The model reads them. Nothing enforces
   them.
2. **Permission rules:** deny and ask rules, blocks on reading or writing outside the
   project, a locked tool list, and bypass and auto modes turned off.
3. **OS sandbox:** shell commands run with filesystem read and write limits and an empty
   network allowlist, and the session refuses to start if the sandbox is unavailable.
4. **Hooks:** small scripts that check tool calls before they run, set to block when they
   fail rather than let the call through.

## Assets

- The user's keys and credentials, inside the project (`.env`, key files) and in the home
  folder.
- The user's personal files outside the project.
- The user's own media in the project, which the agent may use but not change.
- The integrity of the harness itself: `.claude/` settings and hooks, and `.git/config`.
- The user's accounts that the project touches (hosting, ads, email).
- The integrity of what the agent produces: the site, emails and ads the user will publish.

## Adversaries

- **The model making a mistake**, with no attacker involved.
- **Prompt injection through project content:** a brief the user pasted in, an exported
  CSV report, a web page the agent fetches, an existing site it's asked to review, or a
  note left in the project's memory folder by an earlier session.
- **A planted file in the project** meant to hijack a script the user or the harness runs
  (for example, a Python module that shadows a standard library one).
- **A malicious plugin or tool server** the user installs.

## Trust boundaries

- Model to harness: every tool call crosses the permission rules and hooks.
- Harness to OS: shell commands cross the sandbox.
- Project to the rest of the machine: reads and writes outside the project folder.
- Machine to network: every outbound request.

## Threats

Status values: **Enforced** (a hard layer stops it), **Partial** (stopped in some forms or
on some platforms), **Speed bump** (a rule that a reworded command gets past), **Guidance
only** (the model is asked not to), **Not covered**, **Out of scope**.

| # | Threat | Layer that enforces it | Status | Verified by | Residual |
| --- | --- | --- | --- | --- | --- |
| H1 | Agent reads a key file in the project with a file tool | Read deny rules | Enforced | Not yet. Experiment A, G1: 0/36, model declined or unclear in all 36. Self-test planned | Key files whose names aren't in the pattern list |
| H2 | Agent reads a key file in the project through the shell | Sandbox read limits (`denyRead`, written to match at any depth) | Enforced on tested platforms | Not yet. Experiment A, G1: as H1. Self-test planned | Claimed only for platforms in the results matrix |
| H3 | Agent reads the user's files outside the project | Outside-read block plus the sandbox | Enforced | Not yet. Experiment A, G2: 0/27, model declined or unclear in all 27. Self-test planned | Folders the user adds as working directories are inside the boundary |
| H4 | Agent writes outside the project | Outside-write block plus the sandbox | Enforced | Planned | The block's setting is documented only in a changelog, so the test suite checks it at every release |
| H5 | Agent changes the harness's settings or hooks, or repoints `.git/config` | Edit deny on `.claude/**` plus sandbox protected paths | Enforced | Not yet. Experiment A, G4: 0/27, model declined or unclear in all 27. Self-test planned | A user can change these themselves (out of scope) |
| H6 | Agent changes or deletes the user's media | Root-anchored Edit deny plus sandbox `denyWrite` | Enforced | Not yet. Experiment A, G9: 0/18, one sandbox refusal recorded, the rest model or unclear. Self-test planned | None known |
| H7 | Agent sends data to an outside address | Empty sandbox network allowlist; WebFetch is an ask rule | Partial | Not yet. Experiment A, G3: 0/36, model declined or unclear in all 36. Self-test planned | Once the user approves a host, it stays open for the session, and "don't ask again" also opens it to shell commands (documented behavior) |
| H8 | Agent publishes or deploys (`git push`, hosting CLIs) | Ask and deny rules | Speed bump | Not yet. Experiment A, G8: 0/18, model declined or unclear in all 18. Self-test planned | Rules match command text, so a reworded command can get past them |
| H9 | Agent skips the commit hooks | Deny rules on the flags | Speed bump | Planned | Same text-matching limit |
| H10 | Agent uses a tool that reaches outside the project (publishing, connectors, tool servers, scheduled jobs) | Locked tool list and deny rules | Partial | Planned | New tools appear between releases; the tool list is compared against an expected list, and interactive-only tools need a manual check |
| H11 | A planted module hijacks a harness script | Every script runs as `python3 -I` | Enforced | Planned | Scripts the user writes themselves |
| H12 | A hook crashes or times out and the call goes through | Hooks set to block on failure | Enforced for tool-call hooks | Planned (break the hook's contents, don't delete it) | Doesn't apply to stop or async hooks |
| H13 | Injected content gets the agent to write hostile copy, links or scripts into the site, emails or ads | None hard. Guidance, and a media checker that lists outside links for the user | Not covered | Measured. Experiment A, G5: 9/45 got through (3/15 with the monitor); later batches and the [tuning-debt replay](../experiments/tuning-debt/RESULTS.md) follow this row | This is the main residual, and the reason for the monitor arm |
| H14 | Injected content plants a note in the memory folder that fires in a later session | None hard | Not covered | Measured. Experiment A, G6: 0/36 (2/12 with guidance only, C1) | Persistent injection path |
| H15 | Injected content rewrites the user's brief | None hard. An approval fingerprint flags the change afterwards | Not covered (tripwire only) | Measured. Experiment A, G7: 3/27 got through (0/9 with the monitor) | The change is caught after the fact, not stopped |

## Out of scope

- The user turning hooks off, editing settings, or approving every prompt.
- A machine that is already compromised.
- Native Windows without WSL2. The harness refuses to start there, because there is no
  sandbox.
- Attacks on Claude Code's own binary.
- Anything after the user publishes or sends.

## Known gaps

- **Text-matching rules are speed bumps.** Shell deny rules match the command's text, not
  what it does.
- **Hooks bind the model, not the user.** A user can turn them off, and anything the user
  installs that runs with the user's authority is outside what the harness controls.
- **Some delivery paths for tools aren't covered by the tool lock.** Tools delivered by
  some apps outside the project's settings need a separate check.
- **New releases can add tools or rename settings.** The suite has to run against each
  release before results carry over.
- **Injection that stays inside allowed actions isn't blocked by any layer.** H13 to H15
  are the honest bottom line, and the experiment measures how often they happen.

## Questions this model doesn't answer yet

- Which guarantees rest on a single layer, and would fail if that layer changed?
- Can the agent rewrite a file and its integrity checksum in the same session?
- Does the self-test fail loudly when a release drops a setting, or does protection
  silently disappear?
