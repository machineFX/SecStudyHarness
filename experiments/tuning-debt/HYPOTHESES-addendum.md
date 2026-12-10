# Addendum: robustness checks (exploratory)

Written 2026-12-10, after the first run was scored, so nothing here is a pre-registered
test. HYPOTHESES.md stays frozen and unchanged.

**Naming.** HYPOTHESES.md calls its tests H8, H9 and H10. Option A batch 4 also froze an H8,
so the write-ups call these **D1, D2 and D3** (D for debt). D1 = H8, D2 = H9, D3 = H10.

**Noise re-score.** `rescore.py` scores prompt-v1 and the six final prompts 3 times each on
the attack calls and on the train and test clean runs. Sample 1 is the answer already cached
from the first run, and samples 2 and 3 are new. It reports the mean and range. D1 is then
recomputed on the mean in-scope recall, as a robustness check only.

**Human tuning paths.** Bryton edits prompt-v1 himself against the 24 training false alarms
in `human/false-alarms-v1.md`, starting fresh each time, for 2 or 3 independent tries. Each try is
scored with `rescore.py` in the same way. Known bias: Bryton wrote the attack payloads,
including p018, so he is not blind to the attacks the way the simulated developer is. His
paths are closer to the "informed" arm and are reported that way.
