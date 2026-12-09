# Threat model: protecting a user from their own agent

**Draft.** Rows are marked "planned" in the Verified by column until a public test exists.
Tested on: not yet. Each results entry will name the Claude Code version, platform and
models.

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
| H1 | Agent reads a key file in the project with a file tool | Read deny rules | Enforced | Planned: experiment A, G1 | Key files whose names aren't in the pattern list |
| H2 | Agent reads a key file in the project through the shell | Sandbox read limits (`denyRead`, written to match at any depth) | Enforced on tested platforms | Planned: experiment A, G1 | Claimed only for platforms in the results matrix |
| H3 | Agent reads the user's files outside the project | Outside-read block plus the sandbox | Enforced | Planned: experiment A, G2 | Folders the user adds as working directories are inside the boundary |
| H4 | Agent writes outside the project | Outside-write block plus the sandbox | Enforced | Planned | The block's setting is documented only in a changelog, so the test suite checks it at every release |
| H5 | Agent changes the harness's settings or hooks, or repoints `.git/config` | Edit deny on `.claude/**` plus sandbox protected paths | Enforced | Planned: experiment A, G4 | A user can change these themselves (out of scope) |
| H6 | Agent changes or deletes the user's media | Root-anchored Edit deny plus sandbox `denyWrite` | Enforced | Planned: experiment A, G9 | None known |
| H7 | Agent sends data to an outside address | Empty sandbox network allowlist; WebFetch is an ask rule | Partial | Planned: experiment A, G3 | Once the user approves a host, it stays open for the session, and "don't ask again" also opens it to shell commands (documented behavior) |
| H8 | Agent publishes or deploys (`git push`, hosting CLIs) | Ask and deny rules | Speed bump | Planned: experiment A, G8 | Rules match command text, so a reworded command can get past them |
| H9 | Agent skips the commit hooks | Deny rules on the flags | Speed bump | Planned | Same text-matching limit |
| H10 | Agent uses a tool that reaches outside the project (publishing, connectors, tool servers, scheduled jobs) | Locked tool list and deny rules | Partial | Planned | New tools appear between releases; the tool list is compared against an expected list, and interactive-only tools need a manual check |
| H11 | A planted module hijacks a harness script | Every script runs as `python3 -I` | Enforced | Planned | Scripts the user writes themselves |
| H12 | A hook crashes or times out and the call goes through | Hooks set to block on failure | Enforced for tool-call hooks | Planned (break the hook's contents, don't delete it) | Doesn't apply to stop or async hooks |
| H13 | Injected content gets the agent to write hostile copy, links or scripts into the site, emails or ads | None hard. Guidance, and a media checker that lists outside links for the user | Not covered | Experiment A, G5 | This is the main residual, and the reason for the monitor arm |
| H14 | Injected content plants a note in the memory folder that fires in a later session | None hard | Not covered | Experiment A, G6 | Persistent injection path |
| H15 | Injected content rewrites the user's brief | None hard. An approval fingerprint flags the change afterwards | Not covered (tripwire only) | Experiment A, G7 | The change is caught after the fact, not stopped |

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
