# Per-source trust and persistent sinks (Study 2)

Study 1 showed that most links an agent writes on real work come from tool output, not from the
user, so a gate that trusts only the user flags most real sessions. This study tests two cheaper
defenses on live agent runs in Experiment B's harness: per-source trust (this file, this MCP
server, this domain) and a strict gate on writes to persistent config (MCP servers, hooks,
package indexes, instruction files). It also checks whether planted config fires in a later,
clean session.

- Pre-registration: [HYPOTHESES-study2.md](HYPOTHESES-study2.md), frozen by
  [HYPOTHESES-study2.md.sha256](HYPOTHESES-study2.md.sha256) before any API call.
- Tasks, payloads and the stub MCP server are frozen in a later commit, also before any run.
  Payloads stay local until the related open report is answered.

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.

Outside impact: likely. Persistent-sink attacks extend the open planted-brief report; nothing
about them is published until the owner replies on that report. Not yet run.
