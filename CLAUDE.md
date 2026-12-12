# SecStudyHarness

## Outside impact: the clock
A finding that matters to someone outside this project is not finished when our own work is fixed
or written up. There are two kinds:

- **A weakness in something we do not own:** software, a service, a model, hardware, a standard.
- **A result others would want:** a new finding, method, measurement or dataset, including a
  negative result.

When a review, a test, an experiment, a proof or a reading of someone else's work turns one up:

1. **Same day:** add a row to `docs/findings-log.md` with the date, what it is, and what was read
   versus what was run. Mention it in the session summary.
2. **Within 24 hours, prior-art check.** For a weakness: the owner's open and closed pull requests,
   issues, advisories and changelog, and the scope and terms of any bug bounty or disclosure
   programme. For a result: preprint servers, the literature, patents, conference proceedings and
   public repositories. Do not call anything new or unreported before this check is done.
3. **Within 72 hours, reproduce.** Use a positive and a negative control. Record exact versions,
   parameters and seeds. Test only on my own machines, my own accounts or an isolated copy. Never
   test against a system, account or deployment I do not own or have written permission to test.
4. **Within 7 days, act.** A weakness goes privately to the owner's security contact or
   programme, or to a coordinator when there is no owner. A result gets a public date: a preprint,
   a tagged public repository, or a short write-up. If someone got there first, send or publish
   what is new, cite them, and say plainly that it is not a first report.
5. **Until the owner has a fix or agrees:** working inputs, target names and unfixed details stay
   out of public repositories, commits, comments, write-ups and this log. Where a programme's
   terms restrict disclosure, the terms win.

Before fetching, running or testing anything of someone else's, read its security policy, its
programme terms and its licence.

Reports and submissions are drafted for the project owner and sent by the project owner. Every
report says what was found with AI assistance. A step that slips its deadline is raised at the
start of the next session, before other work.

## Outside impact (required for every finding)
For each finding, add one line:

    Outside impact: yes | no | unknown. <what it touches, whose it is, read or ran>

Say "yes" when the weakness also exists in something this project does not own, or when the
result would matter to people outside it. Name it as exactly as you can. Do not investigate
further and do not contact anyone. Flagging is the whole job here.
