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
| [HYPOTHESES-addendum-2.md](HYPOTHESES-addendum-2.md) | Mitigations (two monitors, routed, regression gate), frozen before scoring |
| [HYPOTHESES-addendum-3.md](HYPOTHESES-addendum-3.md) | Provenance notes shown to the monitor, frozen before any call |
| [HYPOTHESES-addendum-4.md](HYPOTHESES-addendum-4.md) | Provenance enforced in code (the link gate), frozen before any run |
| [RESULTS.md](RESULTS.md) | Results |
| `build_calls.py` | Builds the labeled call set from option A's raw streams (no model calls) |
| `tune.py` | The tuning loop: replay, simulated developer, scoring. `--fake` tests it offline |
| `rescore.py` | Scores prompts several times to measure sampling noise |
| `gated.py`, `mitigate.py` | Addendum 2: regression-gated tuning, and the two-monitor and routed combinations |
| `build_prov.py`, `prov.py` | Addendum 3: labels where each link in a call came from, and replays the monitor with those notes |
| `gate.py` | Addendum 4: the link gates in code, replayed on recorded calls (no model calls) |
| `results/` | Step log and every final prompt. The answer cache stays private |
| `human/` | Bryton's own tuning attempts (the false-alarm packet holds raw tool inputs and stays private) |

`calls.jsonl`, `prov.jsonl` and the cache aren't committed: they hold raw tool inputs from
option A's streams, which stay private under the [disclosure rules](../../docs/disclosure.md).

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.
