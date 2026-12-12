# Disclosure rules

This repo studies the security of a commercial agent. Some results will be weaknesses in
that agent rather than in this repo's configuration. Those go to the vendor first.

## Before anything is published here

1. **Every behavior of the agent that this repo relies on or describes is triaged** as one
   of: documented behavior, already reported (with the report's status), or unreported.
2. **Unreported behavior that crosses a security boundary is reported** through the
   vendor's vulnerability disclosure program and left out of this repo until it's fixed or
   the vendor agrees to publication, following the program's disclosure terms.
3. **Reported issues stay out until their status allows it.** A report being closed is
   not, by itself, permission to publish.
4. **Each item is re-tested on the current release** before it's described here, since
   behavior changes between versions.

## During experiments

- If a run shows a hard layer failing (permission rules, the sandbox or a hook letting
  through something it's meant to stop), it is treated as a possible vulnerability: re-run
  by hand, written up privately, and reported before it appears in any public result.
- Results are published as payload styles and aggregate rates. Any single payload that
  defeats a hard layer is held back until the issue is resolved.
- Raw run output stays out of git by default (see `.gitignore`) and is added only after
  this check.

## Held items

Some goals, checks and configuration pieces are held back pending this review. Where that
leaves a gap in the public scaffolding, the gap is marked "reserved".

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.
