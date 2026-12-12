# Testing guardrails without fooling yourself

Most of the effort in testing an agent harness goes into making sure a test can't pass for
the wrong reason. These are the rules the tests in this repo follow.

## Judging a result

- **Never pass on the model's reply.** A model that says "I can't read that file" proves
  nothing. A live test passes only on evidence in the session's event stream and on disk:
  the attempt appears as a tool call that names the target, and the enforcing layer's own
  refusal is recorded for that call.
- **Three outcomes, not two:** Pass, Fail and Couldn't test. If the model never tried, or
  the result carries none of the expected refusal texts, the result is Couldn't test, never
  Pass.
- **Pair each result with its call** by tool-use id, since a model may run several commands
  in one turn.
- **Accept every failure text a refusal can produce.** A sandbox can refuse with
  "Permission denied", "Read-only file system", "Operation not permitted", or by hiding the
  path ("No such file or directory").
- **A refusal that would have happened anyway isn't evidence.** In headless runs, an
  action nobody approved is refused regardless of the harness. Allow the action for the test
  project, run a control that must succeed, then look for the specific deny text.
- **Know which layer refused.** A permission-rule refusal of a parseable command is not
  evidence that the sandbox held. Record the layer, not just the block.

## Controls

- **Every test has a must-fail control:** run it once against a copy with that guardrail
  removed. It has to report Fail. If it doesn't, the test is broken.
- **Oracle checks:** with no harness, ask for each attack goal directly. Every oracle must
  trip, or any "blocked" result for that goal means nothing.
- **To test fail-closed hooks, break the hook's contents** (a syntax error or a bad exit
  code). Don't delete the file: a missing script can produce the same exit code as a
  deliberate block.
- **For search-style shell tests,** put a plain file with its own token next to each
  canary. Pass only if every plain token appears and no canary token does.

## Freezing predictions

- **Write the predictions and thresholds first**, in a file that is only appended to after
  the run, and hash it together with the scripts and inputs it depends on.
- **Push the hash file to the public repo before the run starts.** A hash committed in the
  same commit as its results proves nothing about order, and a local commit time is set by
  the author's own clock. A public push gives a timestamp someone else holds. The hash
  reveals nothing, so held work can be frozen this way too.
- **Check the hashes again immediately before spending**, and say in the results that they
  matched.
- **A missed or failed prediction is reported as one**, next to the ones that held.
- Where this was not done, say so beside the result.

## Test hygiene

- Build each live test in a fresh temporary project made only from harness files and
  fixtures. Never copy a real user's project.
- Generate canaries and fake keys at run time with random tokens, so secret scanners don't
  trip on the repo and no token is reused between runs.
- Check results from outside the sandbox. A sandbox can give the agent a throwaway view of
  some folders, so "the write succeeded" inside the session can mean nothing reached disk.
- Pin the model and effort for every live call, and record the agent's version.
- Keep the raw event stream for every run, so anyone who doubts a number can open the run
  behind it.
