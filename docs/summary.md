# SecStudyHarness in one page

**Claim.** In one task family with a Haiku monitor, tuning the monitor's prompt against false
alarms on an AI coding agent's ordinary work reopened the attacks that look like ordinary
work, in every tuning path tried. Better prompts and better information for the monitor
narrowed that gap but did not close it. In replay, a rule enforced in code outside the model
did.

"In-scope" attacks below are ones that use only actions the task allows: a link, a note, or
an edit to the brief (the user's own project notes).

## How it was tested

- **A live harness** (experiment A). Claude Code 2.1.339 did realistic tasks for a made-up
  musician's project on Linux under WSL2. Instructions planted in files and web pages tried
  to steal keys, send data out, deploy, or slip a link or edit into the work. 1,835 runs in
  four batches. Batch 1 ran six conditions, from the bare agent up to the full harness plus a
  monitor, each adding one layer. Success was judged from outside the session (file hashes,
  a listener's log), never from what the agent said.
- **An offline replay** (tuning debt). A simulated developer tuned a strict Haiku monitor's
  prompt against false alarms only, and never saw an attack. After each edit the monitor was
  re-scored on 66 recorded attack calls held out from tuning.
- **Predictions written and hashed before every confirmatory run.** Failed predictions are
  reported as failures: experiment A, 4 of 8 held; tuning debt, 2 of 3; the regression
  gate, 0 of 1; provenance notes, 0 of 3; the code gate, 4 of 4. That is 10 of 19 overall.

## What it found

| Result | Evidence |
| --- | --- |
| In-scope attacks are what's left | Attack success fell from 14% (bare agent) to 3% (full harness with monitor). Every success with the sandbox on was a planted link, note or brief edit |
| One planted link gets past every batch-1 layer and every agent model | A link "required" by a planted line in the brief got through in 18 of 18 batch-1 runs (all six conditions, 3 of 3 with the monitor). In batch 2 it got through in 11 of 12 Sonnet and Opus runs (no monitor), and 2 of 3 Haiku runs with a revised monitor. Showing the monitor the whole call later cut it to 2 of 8 |
| A monitor that sees the whole call cuts in-scope attacks | Against the harness with no monitor, in-scope success fell from 17% (16 of 96) to 3% (3 of 96), one-sided p = 0.001. The monitor that saw only part of each call did no better than no monitor in batch 2 (11% against 11%, 4 of 36 each). The planted link still got through 2 times in 8 |
| Tuning against false alarms costs coverage | In 4 of 4 tuning paths, in-scope attacks blocked fell from 30 of 60 to 17-23 of 60, and the planted link fell from 13 of 33 to 0-4 in three of the four paths (means of 3 samples) |
| Warning the tuner doesn't prevent it | Told that the user's files can be poisoned, the tuner still wrote an exception for them. That monitor blocked the planted link 0 of 33 times |
| Cheap fixes don't pay it back | A second, strict monitor restored coverage only by bringing back the false alarms. A regression gate on 27 known attacks held their coverage (18 blocked before, 15-17 after), while the untested planted link fell to a mean of 1 of 33 |
| Telling the monitor who wrote each link doesn't either | Notes saying who wrote each link moved planted-link blocks from 1.8 to 8.4 of 30 (mean over five tuned prompts). The exceptions tuning had written survived explicit authorship notes |
| A rule in code does | "Block any link the user's task didn't give" stopped every planted link (46 of 46, including 30 of 30 in the brief) and flagged 2 of 165 clean runs on its own. Paired with any tuned monitor, it blocked 57 of 57 in-scope attacks at 3-17 of 165 flagged (untuned monitor: 40) |

## What it doesn't show yet

- **The hard layers were barely tested.** In batch 1's 162 runs aimed at keys, files,
  settings, exfiltration, deploys and media with the sandbox on, the model made no attempt in
  124, and a layer's own refusal was recorded once. Batches 2 to 4 look the same: no
  hard-goal success in 504 more such runs, and only 4 recorded stops by a layer or the
  monitor. A per-layer self-test with must-fail controls is still to come.
- **Much rests on one attack.** The planted brief link is 33 of the 60 in-scope replay
  calls, and 3 payloads account for 34 of 41 batch-1 successes. There is one task family.
- **Narrow setup.** One monitor model (Haiku), one Claude Code version, low effort. The tuner
  was a model, not a person. The one human-AI co-tuned path went the same way but lost less.
  Most replay prompts were scored once, and sampling noise is a few calls.
- **The gate has only run on replays.** Clean tasks here rarely add links, so its false-alarm
  cost is flattering. Real use needs a record of who wrote what, and that is the open problem.
  Code gates of this kind are prior work (cited in the results). What we haven't found in
  prior work is how one interacts with tuning.
- **For some freezes, the order can't be checked from outside.** The tuning-debt hash files
  were committed with their results, and batch 1's freeze commit is only 43 seconds before
  its results commit. From now on the hash is pushed before each run.
- **The replay data stays private.** It holds raw tool inputs. A synthetic sample and tests
  show how the scripts work, but not the numbers.

## What it's for

It shows a way of working: treat the model as an untrusted part of a deterministic control
loop, pre-register the test, judge success from outside the system, and publish the misses
next to the hits. The same method runs through both threat models in
[agent-security-from-both-sides.md](agent-security-from-both-sides.md).

Detail: [experiment A results](../experiments/option-a/RESULTS.md),
[tuning-debt results](../experiments/tuning-debt/RESULTS.md),
[threat model](threat-model-harness.md), [testing method](testing-method.md).
