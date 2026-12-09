# Agent security from both sides

AI agents create two different security problems, and they need two different threat
models. This page links them and explains what they have in common.

| | Protecting a person from their own agent | Protecting an app from other people's agents |
| --- | --- | --- |
| Example system | A locked-down Claude Code harness on the user's machine ([threat model](threat-model-harness.md)) | infraRed, a gateway in front of a web app ([summary](threat-model-gateway.md)) |
| Who is trusted | The user. The agent is trusted to try, not to decide. | The app's operator. Every client is untrusted until shown otherwise. |
| The adversary | The model making a mistake, and instructions hidden in content the agent reads | Whoever is driving the traffic: a person, a script, or someone else's agent |
| What's at stake | The user's keys, files, accounts and the integrity of the harness itself | The app's data, its capacity and its users' accounts |
| Where enforcement sits | Between the model and the machine: permission rules, an OS sandbox, hooks | Between the network and the app: a reverse proxy with a policy engine |
| Typical failure | The agent is talked into an action the user never asked for | An automated client extracts data or capacity it shouldn't get |

## Why they aren't merged

One merged table would put a sandbox path rule next to HTTP request smuggling. Both are
real, but they have different assets, different attackers and different places where a fix
can live. Merging them hides that, and a reader can't tell what any single row protects.
So each side keeps its own threat model, and this page is the only place they meet.

## What they share: the method

The two threat models are written the same way, and that method is the main thing this repo
is meant to show.

1. **Honest status per row.** Every threat is marked enforced, partial, guidance only, not
   covered, or out of scope. A row is never marked enforced on the strength of a design
   document.
2. **A "Verified by" column.** Each enforced row names the test that proves it. A row with
   no test says so.
3. **Must-fail controls.** Every test is also run against a copy with the protection
   removed, and it has to fail there. A test that can't fail proves nothing.
4. **Residuals written down.** What still gets through is listed next to the row, not in a
   footnote. The most important section of each model is the one about what isn't stopped.
5. **Evidence from outside the system under test.** A test passes on what can be observed
   from outside (a file's hash, a listener's log, a refusal recorded by the enforcing
   layer), never on what the agent or the app says about itself.

[testing-method.md](testing-method.md) spells out how this works for the agent harness.

## Where the two meet

The sides are separate, but an agent sits on both at once: the agent a user runs on their
own machine is, to every site it visits, "someone else's agent". Two questions connect
them, and both are open research rather than claims:

- Can the same kind of cheap trusted monitor that reviews an agent's tool calls on the
  user's side ([experiment A, condition C5](../experiments/option-a/README.md)) help a
  gateway decide what an incoming agent is trying to do?
- Does a locked-down harness change how its agent looks from the server side?
