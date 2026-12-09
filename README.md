# SecStudyHarness

Public research on securing AI coding agents: what a locked-down agent harness actually
stops, what it doesn't, and how to measure the difference honestly.

> **Status: work in progress.** The threat models and experiment scaffolding are here.
> The guardrail layer itself and the first results land after a disclosure review
> (see [docs/disclosure.md](docs/disclosure.md)). Nothing in this repo claims a
> protection that a test doesn't show.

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

No results yet. When runs are done, this section will hold the results matrix (attack
success rate per condition, with 95% intervals), the Claude Code version and model
snapshots tested, and the date. Every number links to the raw runs behind it.

## Known gaps

The full list is in the [threat model](docs/threat-model-harness.md#known-gaps). The short
version: rules that match command text are speed bumps, hooks bind the model and not the
user, and **no layer stops an injection that stays inside allowed actions**, such as
writing hostile copy or a hostile link into files the agent is supposed to edit. Measuring
that residual is the point of the experiment.

## Reporting a security issue

See [SECURITY.md](SECURITY.md).
