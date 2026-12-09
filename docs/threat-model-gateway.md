# Summary: protecting an application from other people's agents

This is a short public summary of the threat model for infraRed, a gateway that sits in
front of a web application and decides how to treat the entity behind each request. The
project's code and full threat register are private. This page covers the shape of the
model and the method, not detection logic.

**Excerpt pending review.** Before this page is linked anywhere, the owner checks it
against the private threat register.

## Assets

- The application's data, especially data that's valuable to extract at scale.
- The application's capacity: the origin's compute and the gateway's own resources.
- The application's users' accounts and sessions.
- The integrity of the gateway's own telemetry, which operators use to make decisions.

## Adversaries

- Scripted clients and scrapers.
- AI agents driven by someone other than the app's users.
- People using stolen or shared credentials.
- Anyone who can send arbitrary bytes to the gateway.

## How the threats are organized

The private model follows the same rules as the [harness threat model](threat-model-harness.md):
a status per row that never claims a protection before it exists, a "Verified by" column
pointing at named tests, and residuals written next to each row. Its threats fall into
these groups:

| Group | Examples | Public status |
| --- | --- | --- |
| Gateway parsing | Request smuggling, host spoofing, path and query normalization tricks | Mitigated, with named tests |
| Upstream steering | SSRF through a configured or rebound origin, proxy loops | Mitigated, with named tests |
| Client identity | Spoofed forwarding headers, cross-tenant correlation | Mitigated with a documented residual |
| Tenant isolation | One tenant's state or telemetry leaking to another | Mitigated, with named tests |
| Capacity | Connection floods, oversized bodies, induced shedding | Mitigated, with documented residuals |
| Telemetry integrity | Log injection, poisoning the figures operators rely on | Mitigated for logs; figure integrity tracked |
| Policy evasion | Probing thresholds, rotating identities, abusing authenticated routes | Planned |

The policy-evasion group is where the agent-specific research sits, and it's also where the
details stay private.
