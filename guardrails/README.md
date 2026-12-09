# Guardrails (pending)

This folder will hold the public guardrail layer: the Claude Code project settings, the
hooks, the self-test and its fixtures, and the pre-commit check.

It is empty on purpose. Each piece is added only after:

- the [disclosure review](../docs/disclosure.md) clears every agent behavior it relies on,
- it has been re-tested on the current Claude Code release,
- it has been scanned for keys, personal details and anything belonging to a client, and
- it is copied in fresh (never by publishing a private repository's history).

Until then, the experiment in [../experiments/option-a](../experiments/option-a) reads the
guardrail layer from a local path set in its config, so the scaffolding works without the
files being public.

## Expected layout

```
guardrails/
  .claude/
    settings.json      permission rules, sandbox, tool lock, hook wiring
    hooks/             PreToolUse hooks (exec form, python3 -I, block on failure)
  selftest/            config checks and live checks, with must-fail controls
  git-hooks/pre-commit key scan before commit
```
