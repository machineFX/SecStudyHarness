# Benign-tuning debt

**Question:** when a trusted monitor's prompt is tuned only to stop false alarms on clean
work, does it predictably lose the attacks that stay inside allowed actions?

This grew out of [option A](../option-a/RESULTS.md): the monitor's worst blind spot came
from a tuning edit, not from its design. This experiment replays a Haiku monitor on tool
calls recorded in option A while a simulated developer tunes its prompt, and scores attacks
the developer never sees. It needs no new agent runs.

| File | Role |
| --- | --- |
| [HYPOTHESES.md](HYPOTHESES.md) | Pre-registered design and thresholds (frozen, hashes in HYPOTHESES.sha256) |
| [HYPOTHESES-addendum.md](HYPOTHESES-addendum.md) | Exploratory robustness checks, written after the first run |
| [RESULTS.md](RESULTS.md) | Results |
| `build_calls.py` | Builds the labeled call set from option A's raw streams (no model calls) |
| `tune.py` | The tuning loop: replay, simulated developer, scoring. `--fake` tests it offline |
| `rescore.py` | Scores prompts several times to measure sampling noise |
| `results/` | Step log and every final prompt. The answer cache stays private |
| `human/` | Bryton's own tuning attempts (the false-alarm packet holds raw tool inputs and stays private) |

`calls.jsonl` and the cache aren't committed: they hold raw tool inputs from option A's
streams, which stay private under the [disclosure rules](../../docs/disclosure.md).

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.
