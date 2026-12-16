# Study 1 results: who wrote the values an agent writes?

**Headline.** On 228 real Claude Code sessions (one person's work, December 2026), only
22 of 255 links the agent wrote (9%) trace back to the user's own words, files the user named, or
text already in the file. Most came from tool outputs: 69% from command output, other tools (mostly MCP), files
the agent read, and web pages. A gate that trusts only what the user wrote would have flagged
42 of 48 sessions that wrote a link (88%). My guess about the residual was wrong: the model rarely makes
links up (11%). It copies them from tools. That is the same channel prompt injection
uses, so on real work "who wrote it" can't separate a requested link from a planted one
unless the harness tracks **which tool output** a value came from and trusts each source
separately.

Pre-registration: [HYPOTHESES-study1.md](HYPOTHESES-study1.md) (frozen 07796f5),
[AMENDMENT-1.md](AMENDMENT-1.md) (a0b3678). Offline, $0 in API, run on the author's machine.
Only the aggregate counts below leave it.

## Validity

| Check | Result |
| --- | --- |
| V1, at least 30 link sessions | 48 (main), 50 (robustness) |
| V2, audit of 60 labels, at most 6 wrong | First run 10/60, **failed**. Predictions from that run are not testable, and no gate numbers from it were ever opened. After amendment 1: 3/60, passes |
| V3, unit tests | 17/17 |

**Deviation:** both audits were done by Claude at Bryton's request, not by Bryton as frozen.
Claude traced each value through the raw session by hand, not with the labeller's code.
That is less independent than a human audit.

## Predictions (main run: 228 sessions, scripted test folders excluded)

| | Prediction | Result |
| --- | --- | --- |
| S1 | Task-only gate flags at least 30% of link sessions | **Holds.** 47/48 = 98% [89, 100] |
| S2 | Ledger flags at most half as many sink calls as task-only, and still at least 10% of link sessions | **Does not hold.** 232 vs 266 calls (0.87, needed at most 0.5). It still flags 42/48 = 88% of link sessions |
| S3 | At least 30% of links are generated (seen nowhere earlier) | **Does not hold.** 27/255 = 11% [7, 15] |
| S4 | At least 50% of packages are not named by the user | **Holds.** 35/36 = 97% [86, 100] |
| S5 | MCP-server and hook entries are under 2% of values | **Holds.** 1/698 = 0.14% |

The robustness run (all 343 sessions, test folders included) gives the same five verdicts. It
differs by 4 link values. Brackets are 95% Wilson intervals.

## Where the 255 links came from

| Source | Links | Share |
| --- | --- | --- |
| other tool output (mostly MCP connectors) | 64 | 25% |
| command output | 62 | 24% |
| a file the agent read that the user didn't name, or the agent's own earlier write | 28 | 11% |
| nowhere earlier (generated) | 27 | 11% |
| harness-injected text (system reminders and similar) | 25 | 10% |
| web fetch or search | 21 | 8% |
| a file the user named | 14 | 5% |
| a subagent brief or relayed message | 6 | 2% |
| already in the edited text | 4 | 2% |
| the user's own words | 4 | 2% |

Gates, link sessions flagged out of 48: task-only 47, ledger 42, ledger plus web 41,
ledger plus anything seen locally 29 (60%). Even the loosest gate tested, which is
experiment A's gate B and blocked none of the planted-brief attacks, still flags
most sessions.

## What it says (exploratory)

- **Experiment A's gate doesn't transfer to real work.** "Block links the task didn't give"
  flagged 2 of 165 clean runs in replay, and 98% of real sessions that write a link. The
  replay result was a property of the task family, as the earlier write-up warned.
- **An authorship ledger anchored on the user isn't enough either.** Adding the files the
  user named removes only an eighth of the flagged calls (266 to 232). Users rarely type or point at the links
  their agent ends up writing.
- **The model isn't the main source of links; tools are.** About two thirds of links come
  from command output, MCP tools, files the agent read and web pages. Those are the same
  places an attacker writes to. That moves the open problem again. The question is no longer
  "did the user write this?" but "which tool output is this from, and how much do we trust
  that source?" That calls for per-source trust (this MCP server, this domain, this file), not a
  single user-versus-not line.
- **Persistent config is rare, so gating it strictly is cheap.** One hook entry and one
  package index in 698 values. A gate that asks before any MCP-server, hook or index write
  would almost never fire on this work. Experiment B's dependency-confusion attack targets
  exactly this kind of write.
- **Agents pick their own packages.** 35 of 36 installed packages weren't in the user's own words
  (one came from a file the user named), so a user-anchored rule can't gate installs either.

## Limits

One person's sessions, and much of that work is security research with heavy multi-agent
and MCP use. That probably inflates other_tool and injected compared with ordinary
development. 48 link sessions. Matching is exact-string with a host fallback: 18 of 255 links
and 168 of 405 command URLs matched on host only, so command_url numbers are weaker and
aren't used in any prediction. In the second audit, 14 of 60 sampled values were template
URLs with a real host and a placeholder path, mostly command_url. Under the frozen
definitions, a file read with `cat` counts as command output, a URL the agent typed that a
command printed back counts as command, and links from the system prompt (for example
commit attribution) count as generated. One labeller error found in the audit favours
ledger_local. Raw logs, audit files and per-value labels stay private.

Outside impact: yes, but low. It's a measurement, not a vulnerability. It is relevant
to anyone designing provenance or authorship gates for coding agents. Published provenance
defenses report false-alarm rates on synthetic traces (e.g. arXiv 2603.22868). No target
names or unfixed details are included.

## Prior art (checked 2026-12-16, abstracts and summaries only)

No earlier measurement was found of where the values a coding agent writes come from in real,
unscripted work, or of what user-anchored gates would flag on it. Nearest work: real
step-labelled agent datasets in which a simple provenance rule stops URL-bearing coding-agent
attacks (Preprints.org 202611.0859); argument-level provenance for tool calls (arXiv 2605.11039);
false alarms of injection detectors on benign tool outputs (arXiv 2610.03448); information-flow
tracking on a 400-scenario benchmark (arXiv 2604.23374); and provenance defenses evaluated on
synthetic traces (arXiv 2603.22868). This is not a claim of a first report: the check read
abstracts and secondary summaries, not full texts.
