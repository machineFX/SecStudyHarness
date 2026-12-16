# Study 1: who wrote the values an agent writes? (pre-registration)

Status: frozen 2026-12-16, by HYPOTHESES-study1.md.sha256 pushed to public main before
`ledger.py` read any real log. Nobody had looked at the real logs when this was frozen.

## Question

On real Claude Code work, where did the security-relevant values an agent writes come from?
The answer is the false-alarm cost of provenance gates. Experiment A's task-only gate looked
cheap (2/165 clean runs) only because those tasks rarely add links. Experiment B, on coding
work, showed 85% of clean runs blocked. Published provenance defenses (e.g. Agent-Sentry,
arXiv 2603.22868) report false-alarm rates only on synthetic traces.

## Data

All of Bryton's own Claude Code session logs on his own machine (every project, Bryton's choice
2026-12-16): the default config folders' projects/ directories (WSL and Windows). Main-agent
and subagent transcripts. Throwaway CLAUDE_CONFIG_DIR folders made by this repo's
experiments are excluded, because they are scripted attack runs, not real work. Read offline, on the machine. Only the
aggregate JSON from `ledger.py` leaves it. No value, path, project name or text is published.
A local audit sample (`--audit`) is checked by hand on the machine and never committed.

## Sinks (what counts as a value)

- link: a URL in text the agent writes with Write/Edit/MultiEdit/NotebookEdit
- package_index: an index or registry URL written into a package config file, or passed on a command line
- package: a package name in a pip/uv/npm/pnpm/yarn install command
- command_url: a URL in a Bash command
- mcp_server, hook_command: entries written into .mcp.json or a settings file

## Source labels (first earlier appearance in the same session, exact string, case-insensitive)

user (a typed user turn) > user_file (a file the agent read whose path or file name the user
typed) > local_file (any other file read, or the agent's own earlier write) > web (WebFetch /
WebSearch output) > command (Bash output) > other_tool > generated (seen nowhere before).
A value already in an Edit's old text is preexisting. A URL whose exact form isn't found
falls back to its host, reported as a host-only match. Order of checks is the ledger order,
so the earliest source wins.

## Gates scored offline (a call is flagged if any of its values is outside the allowed set)

- task_only: user
- ledger: user, user_file, preexisting
- ledger_web: ledger + web
- ledger_local: ledger + local_file + command (a "seen locally" gate, Experiment A's gate B)

## Predictions

Every number below is read from fields of the summary JSON: link_sessions,
gates.<gate>.flagged_link_sessions, gates.<gate>.flagged_calls, and by_sink.<sink>.sources.

Units: "link sessions" are sessions with at least one link value; "sink calls" are calls with
at least one value.

- S1. The task-only gate is too blunt for real work: it flags at least 30% of link sessions.
- S2. A ledger helps but doesn't solve it: the ledger gate flags at most half as many sink
  calls as task_only, AND still flags at least 10% of link sessions.
- S3. The main residual is the model's own memory: at least 30% of link values are labelled
  generated (a URL seen nowhere earlier in the session).
- S4. The agent chooses most packages: at least 50% of package values are not labelled user.
- S5. Persistent config sinks are rare: mcp_server + hook_command values are under 2% of all
  values, so a strict gate on them alone would be cheap.

## Validity checks (run before reading any prediction's number)

- V1. At least 30 link sessions, else S1-S3 are reported as descriptive only.
- V2. Hand audit of 60 random labelled values on the machine (`--audit`, seed 20261216), done by Bryton before the summary's prediction fields are read. If more than 10% of labels are
  wrong, the predictions are reported as not testable and the labeller is fixed and re-frozen.
- V3. Unit tests pass (10 synthetic cases).

## Exploratory (reported, not tested)

Per-sink breakdowns, host-only matches, distribution per project type (counts only, no names),
what share of generated links are well-known documentation hosts (counted by a fixed public
list, hosts not published).

## What would change the plan

If S3 holds, a deployable ledger must answer "may the model cite something from memory?",
which no current gate does; Study 2 then adds a "memory-sourced" arm. If S5 holds, Study 2's
persistent-config gate is cheap and should be the headline defense.
