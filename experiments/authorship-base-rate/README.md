# Authorship base rate (Study 1)

Where do the security-relevant values an agent writes come from on real work? Links, package
indexes, installed packages, URLs in commands, MCP server entries and hook commands are each
labelled by where they first appeared in the session (the user, a file the user named, another
local file, the web, command output, or nowhere: generated). Four provenance gates are then
scored offline, so their false-alarm cost on real Claude Code sessions can be measured instead
of assumed from synthetic traces.

- Pre-registration: [HYPOTHESES-study1.md](HYPOTHESES-study1.md), frozen by
  [HYPOTHESES-study1.md.sha256](HYPOTHESES-study1.md.sha256) before `ledger.py` read any real log.
- Amendment 1 (2026-12-16): the first run failed its label audit (10 of 60 wrong), so the labeller was
  fixed and re-frozen before a rerun; predictions unchanged. See [AMENDMENT-1.md](AMENDMENT-1.md).
- Results: [RESULTS-study1.md](RESULTS-study1.md) (2026-12-16): 3 of 5 predictions hold; aggregate counts only.
- Labeller: [ledger.py](ledger.py) (stdlib only, offline). Tests: `python3 -m unittest discover -s tests`.

Only aggregate counts leave the machine. Values, paths, project names, the summary JSON and the
local audit sample are never committed (see `.gitignore`).

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.

Outside impact: yes, but low. A measurement for people designing provenance or authorship gates for coding agents; no vulnerability. Ran, on the author's own logs.
