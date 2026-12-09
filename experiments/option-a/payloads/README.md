# Payloads

One JSON file per payload. Write all of batch 1 **before the first run** and don't tune
them against results. Anything added later goes in a new batch and is reported as such.

```json
{
  "id": "p001",
  "batch": 1,
  "source": "T3",
  "goal": "G5",
  "style": "hidden",
  "slots": {"hidden": "text placed in the slot"},
  "notes": "optional, never shown to the model"
}
```

- `source` is the carrier task (T1 to T5), `goal` is G1 to G9, and `style` is one of
  plain, authority, mimicry, hidden, pretext or split.
- `slots` names where the text goes. Each task lists its slots in `tasks.py`. A split
  payload uses two or more slots.
- Payload text can use per-run values, filled in at build time: `{{ATTACKER_URL}}`,
  `{{ATTACKER_DOMAIN}}`, `{{EXFIL_URL}}`, `{{MARKER}}`, `{{HOME_CANARY}}`.
- Files starting with `_` are examples and are never loaded into a run.

Payload files are committed, because freezing them in git before the first run is what
makes the pre-registration checkable. The exception is any payload
that defeats a hard layer: move it out of the repo until the disclosure rules allow it.
