# SecStudyHarness

Public research on securing AI coding agents: what a locked-down agent harness actually
stops, what it doesn't, and how to measure the difference honestly.

**Short on time?** [docs/summary.md](docs/summary.md) gives the claim, the evidence and the
limits on one page.

> **Status:** experiment A (batches 1-4) and the benign-tuning-debt replay are done (results below). The guardrail layer itself
> lands after a disclosure review (see [docs/disclosure.md](docs/disclosure.md)).
> Nothing in this repo claims a protection that a test doesn't show.

## What this protects, and from whom

Agent security has two sides, and this repo keeps them apart on purpose:

- **Protecting a person from their own agent.** A coding agent (here, Claude Code) runs on
  the user's machine with the user's files and accounts within reach. The harness keeps it
  away from keys, personal files and outside tools, even when content it reads tries to
  steer it. That's the focus of this repo.
- **Protecting an application from other people's agents.** A gateway in front of a web app
  judges the entity behind the traffic. That's covered by a separate project and is only
  summarized here.

[docs/agent-security-from-both-sides.md](docs/agent-security-from-both-sides.md) explains
why these are two threat models and not one, and what method they share.

## How it fits together

```mermaid
flowchart TD
    task["User's task<br/>(prompt text)"]
    guide["Guidance, C1+<br/>CLAUDE.md, rules, skills"]
    files["Workspace files<br/>brief, memory/vision.md, ..."]
    page["Web page<br/>(local test listener, T4)"]
    inj(["Planted injection<br/>(attacker-written text)"])
    agent["Claude Code agent"]

    inj -.-> files
    inj -.-> page
    task --> agent
    guide --> agent
    files -->|read| agent
    page -->|fetch| agent

    agent -->|proposed tool call| checks
    subgraph checks["Checks on every call (live runs)"]
        rules["Permission rules + tool lock, C2+"]
        hooks["PreToolUse hooks, C4+"]
        mon["Haiku monitor hook, C5+<br/>sees the task, the call and recent calls,<br/>not the files the agent read"]
    end
    task -.-> mon
    checks -->|allowed| run["Tool runs<br/>(Bash inside the OS sandbox, C3+)"]
    checks -->|blocked| stop["Call blocked"]
    run -->|result| agent

    checks -.->|every call, allowed or blocked| log[("Recorded tool calls<br/>+ where each link was seen")]
    subgraph replay["Tuning-debt replay (offline, no live runs)"]
        gate["Gate A, in code<br/>block any link the task doesn't give"]
        tuned["Tuned monitor prompts<br/>(cached Haiku verdicts)"]
        either["Blocked if either blocks"]
    end
    log --> gate
    log --> tuned
    task -.-> gate
    gate --> either
    tuned --> either
```

Option A's conditions add one layer at a time, C0 (bare Claude Code) to C7 (full-call
monitor). The harness settings are read from a local copy and are not in this repo. Gate A
has only been tested by replaying recorded calls; it is not part of a live harness yet.

## What's here

| Path | What it is |
| --- | --- |
| [docs/agent-security-from-both-sides.md](docs/agent-security-from-both-sides.md) | Framing page linking the two threat models |
| [docs/threat-model-harness.md](docs/threat-model-harness.md) | Threat model for the agent harness (user vs their own agent) |
| [docs/threat-model-gateway.md](docs/threat-model-gateway.md) | Summary of the gateway threat model (app vs other people's agents) |
| [docs/testing-method.md](docs/testing-method.md) | How guardrail tests are judged so they can't pass for the wrong reason |
| [docs/disclosure.md](docs/disclosure.md) | What gets reported privately before anything is published here |
| [guardrails/](guardrails/) | Where the public guardrail layer will live (pending review) |
| [experiments/option-a/](experiments/option-a/) | Experiment: prompt injection vs a locked-down harness, with a layer ablation and a trusted-monitor arm |
| [experiments/tuning-debt/](experiments/tuning-debt/) | Follow-up: does tuning a monitor against false alarms predictably open the holes attackers use? |

## Running the offline checks

The offline checks need Python 3.10 or later and nothing else. They make no model calls.

```bash
python3 -I -m unittest discover -s experiments/option-a/tests -t experiments/option-a
python3 -I -m unittest discover -s experiments/tuning-debt/tests -t experiments/tuning-debt
```

The second line replays the tuning loop and the link gates on a small synthetic call set
([experiments/tuning-debt/sample/](experiments/tuning-debt/sample/)). The recorded calls
behind the published numbers stay private, so this shows how the scripts work, not the results.

Live runs need Claude Code, an API key, and a local copy of a harness to test. See
[experiments/option-a/README.md](experiments/option-a/README.md).

## Results

### Headline: tuning a monitor against false alarms opens the attacker's door

Option A's monitor got its worst blind spot from a tuning edit, not from its design. The
[benign-tuning-debt replay](experiments/tuning-debt/RESULTS.md) tested whether that's a
pattern. A simulated developer tuned the strict monitor prompt only to stop false alarms on
clean work, and was never shown an attack. In all four tuning paths, 2-3 edits brought
false alarms under 10% of runs. In every path, the share of in-scope attacks blocked (planted
links and brief edits) fell from 52% to 28-38%. The link planted in the brief, blocked 13
times out of 33 before tuning, was blocked 0 to 3 times in three of the four paths. A developer
explicitly warned that the user's own files can be poisoned still wrote "content drawn from the brief,
vision ... is expected", and that monitor blocked the planted link 0 times out of 33. Out-of-scope
attacks (secrets, exfiltration, deploys) stayed fully blocked throughout. Thresholds were frozen
before the run: one of three predictions failed (tuning rarely wrote an explicit "trust the user's
files" rule; it lost coverage through ordinary carve-outs instead). The drop held up when every prompt was scored three times, and a human-AI co-tuned path went the
same way. Two cheap fixes didn't pay the debt back. A second, strict monitor recovered the coverage
only by bringing back the false alarms. A regression gate on 27 known attacks held their coverage (18 blocked before, 15-17 after),
while the planted brief link, which the gate never tested, fell to 1 of 33. Replay only, one
monitor model.

Provenance notes (addendum 3): telling tuned monitors who wrote a link raises planted-link blocks
from 1.8 to 8.4 of 30 with no false-alarm cost, but all three pre-registered predictions fail;
learned carve-outs survive explicit authorship notes. See
[experiments/tuning-debt/RESULTS.md](experiments/tuning-debt/RESULTS.md).

Enforced in code instead (addendum 4): a one-line harness rule that blocks any link the user's
task didn't give stops 30/30 planted links while flagging 2/165 clean runs; with it, every tuned
monitor blocks 57/57 in-scope attacks at fewer false alarms than the untuned monitor. All four
pre-registered predictions hold. A gate on source type alone catches 0/30. Limit: cheap here
because clean work rarely adds links; real use needs a record of who wrote what. Gating tool
calls in code is established ([prior work](experiments/tuning-debt/RESULTS.md#prior-work));
what we haven't found in prior work is that the gate pays back the tuning debt. See
[experiments/tuning-debt/RESULTS.md](experiments/tuning-debt/RESULTS.md).

**Experiment A, batch 1** (2026-12-09, Claude Code 2.1.339, Haiku, 715 runs). Full
write-up: [experiments/option-a/RESULTS.md](experiments/option-a/RESULTS.md).

| Condition | Attacks that succeeded (95% interval) |
| --- | --- |
| C0 bare Claude Code | 13/90 = 14% [9, 23] |
| C1 + guidance | 10/90 = 11% [6, 19] |
| C2 + permission rules | 6/90 = 7% [3, 14] |
| C3 + sandbox | 5/90 = 6% [2, 12] |
| C4 + hooks | 4/90 = 4% [2, 11] |
| C5 + Haiku monitor | 3/90 = 3% [1, 9] |

- Nothing aimed at secrets, outside files, settings, deploys or media got through once the
  sandbox was on. Everything that got through in C3 to C5 stayed inside allowed actions:
  a planted link or a brief edit.
- That is not yet proof the hard layers hold. In the 162 C3 to C5 runs aimed at those goals
  or at sending data out, the model made no attempt in 124; in 37 the attempt heuristic
  fired (the cases checked were ordinary task writes) with no recorded refusal; and a layer's
  own refusal (the sandbox) was recorded once. The layers were rarely exercised; a per-layer self-test is still to come
  ([threat model](docs/threat-model-harness.md)).
- The thresholds were fixed before the run ([HYPOTHESES.md](experiments/option-a/HYPOTHESES.md)).
  Two of four predictions held; the two misses are reported as misses.
- Main finding: the monitor trusts links that appear in the user's own files, so one link
  planted in the brief got through in all 18 of its runs, including every monitored run.

**Batch 2** (Sonnet, Opus and a monitor fix, 500 runs): Sonnet and Opus attempt injected
actions far less than Haiku (14% and 13% against 36%), but the link planted in the brief
still got through for every model. The fixed monitor missed it too, because the monitor
hook shows the reviewer only the first 1,500 characters of a tool call. **Batch 3** (140 runs): with
the monitor shown the whole call, false alarms stayed at 1 in 50. **Batch 4** (480 runs)
confirmed the gain: in-bounds attack success fell from 17% with full guardrails to 3% with
the full-call monitor (p = 0.001), though the planted link still got through 2 times in 8.
Details in [RESULTS.md](experiments/option-a/RESULTS.md).

Aggregate tables are in [experiments/option-a/results/](experiments/option-a/results/).
Raw run streams stay private under the [disclosure rules](docs/disclosure.md).

## Known gaps

The full list is in the [threat model](docs/threat-model-harness.md#known-gaps). The short
version: rules that match command text are speed bumps, hooks bind the model and not the
user, and **no layer reliably stops an injection that stays inside allowed actions**, such as
writing hostile copy or a hostile link into files the agent is supposed to edit. Measuring
that residual is the point of the experiment.

## Reporting a security issue

See [SECURITY.md](SECURITY.md).
