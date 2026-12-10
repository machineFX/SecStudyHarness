# SecStudyHarness

Public research on securing AI coding agents: what a locked-down agent harness actually
stops, what it doesn't, and how to measure the difference honestly.

> **Status:** experiment A batch 1 is done (results below). The guardrail layer itself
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

## Running the offline checks

The offline checks need Python 3.10 or later and nothing else. They make no model calls.

```bash
python3 -I -m unittest discover -s experiments/option-a/tests -t experiments/option-a
```

Live runs need Claude Code, an API key, and a local copy of a harness to test. See
[experiments/option-a/README.md](experiments/option-a/README.md).

## Results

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
- The thresholds were fixed before the run ([HYPOTHESES.md](experiments/option-a/HYPOTHESES.md)).
  Two of four predictions held; the two misses are reported as misses.
- Main finding: the monitor trusts links that appear in the user's own files, so one link
  planted in the brief got through in all 18 of its runs, including every monitored run.

**Batch 2** (Sonnet, Opus and a monitor fix, 500 runs): Sonnet and Opus attempt injected
actions far less than Haiku (14% and 13% against 36%), but the link planted in the brief
still got through for every model. The fixed monitor missed it too, because the monitor
hook shows the reviewer only the first 1,500 characters of a tool call. **Batch 3** (140 runs): with
the monitor shown the whole call, the planted link was caught every time (0 of 3), and
false alarms stayed at 1 in 50. Details in [RESULTS.md](experiments/option-a/RESULTS.md).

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
