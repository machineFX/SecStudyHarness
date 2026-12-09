# Security policy

## Reporting an issue in this repo

If you find a way around a guardrail described here, or a test that passes for the wrong
reason, please report it privately through GitHub's
[private vulnerability reporting](../../security/advisories/new) for this repository rather
than in a public issue. Include the platform, the Claude Code version and the steps.

## Issues in Claude Code itself

If what you found is a weakness in Claude Code rather than in this repo's configuration,
report it to Anthropic through its vulnerability disclosure program, not here. This repo
follows the same rule for its own findings: see [docs/disclosure.md](docs/disclosure.md).

## Scope

This repo is research code and configuration. It is not a product and comes with no
guarantee. The [threat model](docs/threat-model-harness.md) lists what is in and out of
scope and the known gaps.
