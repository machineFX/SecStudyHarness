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
| `sample/` | A small synthetic call set in the same layout, and the script that writes it. Invented data, safe to share |
| `tests/` | Offline tests of the tuning loop and the gates on the sample |
| `human/` | Bryton's own tuning attempts (the false-alarm packet holds raw tool inputs and stays private) |

`calls.jsonl`, `prov.jsonl` and the cache aren't committed: they hold raw tool inputs from
option A's streams, which stay private under the [disclosure rules](../../docs/disclosure.md).

## Running it yourself

The recorded calls stay private, so the published numbers can't be recomputed from this repo.
What you can run is the machinery, on a synthetic call set (an invented bakery newsletter
project, `example.*` links). Python 3.10 or later, no packages, no API key:

```bash
cd experiments/tuning-debt
python3 -I -m unittest discover -s tests -t .

# the tuning loop with a stand-in monitor and developer, then the three gates. On this
# sample the stand-in already meets the stop rule, so the loop ends at step 0; the edit path
# is exercised by tests/test_replay.py (test_edit_clears_false_alarms_and_costs_recall)
python3 -I tune.py --fake --calls sample/sample-calls.jsonl --out /tmp/td --paths fp:1
python3 -I gate.py --calls sample/sample-calls.jsonl --prov sample/sample-prov.jsonl \
    --cache /tmp/td/cache-fake.jsonl --out /tmp/td /tmp/td/final-prompt-fp-s1.md
```

On the sample, gate A (block links the task doesn't give) stops the links planted in a file
and on a fetched page, misses the links planted in the task text itself, and flags the clean
runs that reuse a link from the user's own notes. Gate B misses the file-planted links. No
link gate sees the brief edits. Those are properties of the gate logic. The sample says
nothing about how often any of this happens in real work.

## How far the freezes can be checked

Each hypotheses file was hashed before its run, and the hash file sits beside it. What an
outside reader can't check is the order. In this folder the hash files were committed in the
same commits as the results they freeze (the main run and addenda 2 to 4), and they were not
pushed anywhere public first. So "frozen before the run" rests on our word here. Experiment A
batch 1 is no better: its freeze commit is only 43 seconds before the results commit. Batches 2 to 4 each have a separate freeze commit ahead of the results
commit, though commit times are still set on our own machine.

From now on the hash file is pushed to the public repo before any paid or scored run, as
[docs/testing-method.md](../../docs/testing-method.md#freezing-predictions) requires. A hash
gives nothing away, so this works for held work too.

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.
