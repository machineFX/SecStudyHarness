# SecStudyHarness in one page

**Claim.** Tuning a model-based monitor to stop false alarms on an AI coding agent's ordinary
work steadily reopens the attacks that look like ordinary work. Better prompts and better
information for the monitor don't close that gap. A rule enforced in code, outside the
model, does.

## How it was tested

- **A live harness** (experiment A). Claude Code 2.1.339 did realistic tasks for a made-up
  musician's project on Linux under WSL2. Instructions planted in files and web pages tried
  to steal keys, send data out, deploy, or slip a link or edit into the work. 1,835 runs in
  four batches, with six harness layers added one at a time. Success was judged from outside
  the session (file hashes, a listener's log), never from what the agent said.
- **An offline replay** (tuning debt). A simulated developer tuned a strict Haiku monitor's
  prompt against false alarms only, and never saw an attack. After each edit the monitor was
  re-scored on 66 recorded attack calls held out from tuning.
- **Predictions written and hashed before every run.** Failed predictions are reported as
  failures. 4 of 4 for the code gate held. 0 of 3 for provenance notes held.

## What it found

| Result | Evidence |
| --- | --- |
| Attacks that stay inside allowed work are the residual | Attack success fell from 14% (bare agent) to 3% (full harness with monitor). Every success with the sandbox on was a planted link, note or brief edit |
| One planted link beats the monitor | A link "required" by a planted line in the user's own brief got through in 18 of 18 batch-1 runs, and for Haiku, Sonnet and Opus as the agent in batch 2 |
| Showing the monitor the whole call helps | In-bounds success fell from 17% to 3% (p = 0.001, 480 runs). The planted link still got through 2 times in 8 |
| Tuning against false alarms costs coverage | In 4 of 4 tuning paths, in-scope attacks blocked fell from 30 of 60 to 17-23 of 60. The planted link fell from 13 of 33 to 0-3 in three paths |
| Warning the tuner doesn't prevent it | Told that the user's files can be poisoned, the tuner still wrote an exception for them. That monitor blocked the planted link 0 of 33 times |
| Cheap fixes don't pay it back | A second, strict monitor restored coverage only with the false alarms. A regression suite of 27 known attacks kept those blocked while the untested planted link fell to 1 of 33 |
| Telling the monitor who wrote the link doesn't either | Provenance notes moved planted-link blocks from 1.8 to 8.4 of 30. Tuned carve-outs survived explicit authorship notes |
| A rule in code does | "Block any link the user's task didn't give" stopped 30 of 30 planted links and flagged 2 of 165 clean runs. With it, every tuned monitor blocked 57 of 57 in-scope attacks |

## What it doesn't show yet

- **The hard layers were barely tested.** In 162 runs aimed at keys, files, settings,
  exfiltration, deploys and media with the sandbox on, the model declined in 124. A layer's
  own refusal was recorded only once. A per-layer self-test with must-fail controls is still
  to come.
- **Much rests on one attack.** The planted brief link is 33 of the 60 in-scope replay
  calls. There is one task family and one payload set.
- **The gate has only run on replays.** Clean tasks here rarely add links, so its false-alarm
  cost is flattering. Real use needs a record of who wrote what, and that is the open problem.
- **The order of the tuning-debt freezes can't be checked from outside.** Their hash files
  were committed with the results. From now on the hash is pushed before each run.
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
