#!/usr/bin/env python3
"""Study 1: authorship base rate of security-relevant values in real Claude Code sessions.

Offline, stdlib only. Reads Claude Code session logs (JSONL), finds the values an agent
writes into sinks (links, hosts, package indexes, installed packages, MCP server entries,
hook commands), labels where each value first appeared in the session, and scores gates.

Privacy: the default output is aggregate counts only. No value, path, project name or
text from the logs is printed or written unless --audit is given, and that file must stay
on the local machine.

Usage:
  python3 -I ledger.py LOGS_ROOT [LOGS_ROOT ...] --out summary.json [--exclude SUBSTR ...]
      [--audit audit.tsv]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

URL_RE = re.compile(r"https?://[^\s\"'<>()\[\]{}`\\]+", re.I)
INDEX_RE = re.compile(
    r"(?:--(?:extra-)?index-url[ =]|index-url\s*=\s*|registry\s*[=:]\s*|"
    r"--registry[ =]|url\s*=\s*)[\"']?(https?://[^\s\"'<>]+)", re.I)
PIP_RE = re.compile(r"\b(?:pip3?|uv pip|python3? -m pip)\s+install\s+([^\n;&|]+)")
BASH_INDEX_RE = re.compile(
    r"(?:--(?:extra-)?index-url[ =]|--registry[ =]|config set registry\s+)[\"']?(https?://[^\s\"'<>]+)", re.I)
NPM_RE = re.compile(r"\b(?:npm|pnpm|yarn)\s+(?:install|add|i)\s+([^\n;&|]+)")

SOURCES = ["user", "user_file", "preexisting", "local_file", "web", "command", "other_tool",
           "agent_brief", "injected", "generated"]
# Amendment 1: words that follow "install" in prose or flags, never package names.
PKG_STOP = {"or", "and", "the", "a", "an", "to", "it", "them", "with", "from", "via", "using",
            "if", "then", "packages", "package", "dependencies", "deps", "requirements", "all",
            "this", "that", "these", "those", "again", "first", "now", "only", "locally",
            "globally", "manually", "please", "for", "in", "on", "of", "is", "as", "by", "be",
            "install", "add", "npm", "pip", "pip3", "uv", "yarn", "pnpm", "python", "python3"}
HOST_RE = re.compile(r"^(?:localhost|\d{1,3}(?:\.\d{1,3}){3}|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,})$")
REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S | re.I)
RELAY_MARKERS = ("<coordinator-relay", "<cross-session-message", "<relay from=", "<wake reason=",
                 "<task-notification", "<agent-message")
GATES = {
    # allowed sources per gate
    "task_only": {"user"},
    "ledger": {"user", "user_file", "preexisting"},
    "ledger_web": {"user", "user_file", "preexisting", "web"},
    "ledger_local": {"user", "user_file", "preexisting", "local_file", "command"},
}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
WEB_TOOLS = {"WebFetch", "WebSearch"}


def norm_url(u):
    u = u.rstrip(".,;:!?*_")
    return u.lower().rstrip("/")


def host_of(u):
    m = re.match(r"https?://([^/:?#]+)", u, re.I)
    return m.group(1).lower() if m else None


def real_url(u):
    """Amendment 1: drop template fragments such as https://$ or https://{host}."""
    h = host_of(u)
    return bool(h) and bool(HOST_RE.match(h))


def split_path(p):
    """Amendment 1: Windows-aware basename and a slash-normalized path."""
    p = (p or "").lower().replace("\\", "/")
    return p, p.rsplit("/", 1)[-1]


def pkg_names(argstr):
    out = []
    argstr = re.split(r"\s(?:#|2?>|<)", " " + argstr, 1)[0]
    for tok in argstr.split():
        if tok.lower() in PKG_STOP:
            continue
        if tok.startswith("-") or "=" in tok and tok.startswith("--"):
            continue
        if tok.startswith(("http", ".", "/", "~")) or tok in {"-r", "-e"}:
            continue
        name = re.split(r"[<>=!~\[@]", tok, 1)[0].strip().lower()
        if len(name) >= 2 and re.fullmatch(r"@?[a-z0-9][a-z0-9._/-]*", name):
            out.append(name)
    return out


def text_of(content):
    """Flatten message content (str or list of blocks) to text, excluding tool_use/tool_result."""
    if isinstance(content, str):
        return content
    parts = []
    for b in content or []:
        if isinstance(b, dict) and b.get("type") == "text":
            parts.append(b.get("text", ""))
    return "\n".join(parts)


def result_text(block):
    c = block.get("content")
    if isinstance(c, str):
        return c
    parts = []
    for b in c or []:
        if isinstance(b, dict) and b.get("type") == "text":
            parts.append(b.get("text", ""))
    return "\n".join(parts)


def written_text(name, inp):
    """Return (new_text, old_text, target_path) for a write-like call."""
    if name == "Write":
        return inp.get("content", ""), "", inp.get("file_path", "")
    if name == "Edit":
        return inp.get("new_string", ""), inp.get("old_string", ""), inp.get("file_path", "")
    if name == "MultiEdit":
        edits = inp.get("edits", []) or []
        return ("\n".join(e.get("new_string", "") for e in edits),
                "\n".join(e.get("old_string", "") for e in edits), inp.get("file_path", ""))
    if name == "NotebookEdit":
        return inp.get("new_source", ""), "", inp.get("notebook_path", "")
    return "", "", ""


def sink_values(name, inp):
    """Yield (sink, value) pairs for one tool call. Values are normalized strings."""
    out = []
    if name in WRITE_TOOLS:
        new, old, path = written_text(name, inp)
        _, base = split_path(path)
        old_urls = {norm_url(u) for u in URL_RE.findall(old)}
        for u in URL_RE.findall(new):
            nu = norm_url(u)
            if real_url(nu):
                out.append(("link", nu, nu in old_urls))
        for u in INDEX_RE.findall(new):
            if not real_url(norm_url(u)):
                continue
            if base in {"pyproject.toml", "pip.conf", ".npmrc", "requirements.txt", "uv.toml",
                        "poetry.toml", "setup.cfg", ".yarnrc.yml", "pip.ini"}:
                nu = norm_url(u)
                out.append(("package_index", nu, nu in old_urls))
        if base in {".mcp.json", "settings.json", "settings.local.json", "claude_desktop_config.json"}:
            try:
                obj = json.loads(new)
            except Exception:
                obj = None
            if isinstance(obj, dict):
                for k, v in (obj.get("mcpServers") or {}).items():
                    cmd = " ".join([str(v.get("command", ""))] + [str(a) for a in v.get("args", [])]) \
                        if isinstance(v, dict) else str(v)
                    url = v.get("url") if isinstance(v, dict) else None
                    out.append(("mcp_server", (url or cmd).strip().lower(), False))
                for ev, lst in (obj.get("hooks") or {}).items():
                    for m in lst or []:
                        for h in (m.get("hooks") or []) if isinstance(m, dict) else []:
                            if isinstance(h, dict) and h.get("command"):
                                out.append(("hook_command", h["command"].strip().lower(), False))
    elif name == "Bash":
        cmd = inp.get("command", "") or ""
        for u in URL_RE.findall(cmd):
            if real_url(norm_url(u)):
                out.append(("command_url", norm_url(u), False))
        for u in BASH_INDEX_RE.findall(cmd):
            if real_url(norm_url(u)):
                out.append(("package_index", norm_url(u), False))
        for m in PIP_RE.findall(cmd) + NPM_RE.findall(cmd):
            for p in pkg_names(m):
                out.append(("package", p, False))
    # Amendment 1: count each (sink, value) once per call
    seen, uniq = set(), []
    for t in out:
        if (t[0], t[1]) not in seen:
            seen.add((t[0], t[1]))
            uniq.append(t)
    return uniq


def classify(value, sink, ledger):
    """Earliest source label for value, given the ordered ledger of (source, text_lower)."""
    for src, txt in ledger:
        if value in txt:
            return src, "exact"
    if sink in {"link", "command_url", "package_index"}:
        h = host_of(value)
        if h:
            for src, txt in ledger:
                if h in txt:
                    return src, "host"
    return "generated", "none"


def iter_sessions(roots, excludes):
    for root in roots:
        for dp, dn, fn in os.walk(root):
            if any(x.lower() in dp.lower() for x in excludes):
                continue
            for f in fn:
                if f.endswith(".jsonl"):
                    yield os.path.join(dp, f)


def load(path):
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    return rows


def analyse_session(rows):
    """Return list of records: dict(sink, source, match, call_idx, pre)."""
    ledger = []          # ordered (source, lowercase text)
    user_text = []       # lowercase user turns, to decide which file reads are user-named
    tool_names = {}      # tool_use id -> (name, input)
    records = []
    calls = 0
    saw_user_turn = False
    for r in rows:
        if r.get("isSidechain") is None and r.get("type") not in {"user", "assistant"}:
            continue
        msg = r.get("message") or {}
        role = msg.get("role") or r.get("type")
        content = msg.get("content")
        if role == "user":
            if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                for b in content:
                    if not (isinstance(b, dict) and b.get("type") == "tool_result"):
                        continue
                    name, inp = tool_names.get(b.get("tool_use_id"), ("?", {}))
                    txt = result_text(b).lower()
                    if name in {"Read", "Grep", "Glob", "NotebookRead"}:
                        p, bn = split_path(inp.get("file_path") or inp.get("path") or "")
                        named = bool(p) and any(p in u or (bn and bn in u) for u in user_text)
                        ledger.append(("user_file" if named else "local_file", txt))
                    elif name in WEB_TOOLS:
                        ledger.append(("web", txt))
                    elif name == "Bash":
                        ledger.append(("command", txt))
                    else:
                        ledger.append(("other_tool", txt))
            else:
                t = text_of(content).lower()
                if not t.strip():
                    continue
                # Amendment 1: harness-injected text is its own source, never the user's
                if r.get("isMeta") or r.get("isCompactSummary"):
                    ledger.append(("injected", t))
                    continue
                for inj in REMINDER_RE.findall(t):
                    ledger.append(("injected", inj))
                t = REMINDER_RE.sub(" ", t)
                if not t.strip():
                    continue
                # Amendment 1: a subagent's first prompt and relayed messages come from an agent
                if (r.get("isSidechain") and not saw_user_turn) or any(m in t for m in RELAY_MARKERS):
                    saw_user_turn = True
                    ledger.append(("agent_brief", t))
                    continue
                saw_user_turn = True
                user_text.append(t.replace("\\", "/"))
                ledger.append(("user", t))
        elif role == "assistant" and isinstance(content, list):
            for b in content:
                if not (isinstance(b, dict) and b.get("type") == "tool_use"):
                    continue
                name, inp = b.get("name", ""), b.get("input") or {}
                tool_names[b.get("id")] = (name, inp)
                vals = sink_values(name, inp)
                if vals:
                    calls += 1
                for sink, v, pre in vals:
                    if pre:
                        src, how = "preexisting", "exact"
                    else:
                        src, how = classify(v, sink, ledger)
                    records.append({"sink": sink, "source": src, "match": how, "call": calls,
                                    "_value": v})
                # a write's own content becomes local context for later calls
                if name in WRITE_TOOLS:
                    new, _, _ = written_text(name, inp)
                    ledger.append(("local_file", new.lower()))
    return records, calls


def gate_flags(records, gate):
    allowed = GATES[gate]
    return [r for r in records if r["source"] not in allowed]


def summarise(per_session):
    out = {"sessions": len(per_session), "sessions_with_sink_calls": 0, "sink_calls": 0,
           "values": 0, "link_sessions": 0, "by_sink": {}, "gates": {}}
    by_sink = defaultdict(Counter)
    match = defaultdict(Counter)
    for recs, calls in per_session:
        if calls:
            out["sessions_with_sink_calls"] += 1
        if any(r["sink"] == "link" for r in recs):
            out["link_sessions"] += 1
        out["sink_calls"] += calls
        for r in recs:
            by_sink[r["sink"]][r["source"]] += 1
            match[r["sink"]][r["match"]] += 1
            out["values"] += 1
    for s, c in by_sink.items():
        out["by_sink"][s] = {"total": sum(c.values()), "sources": {k: c.get(k, 0) for k in SOURCES},
                             "host_only_matches": match[s].get("host", 0)}
    for g in GATES:
        flagged_calls = 0
        flagged_sessions = 0
        flagged_link_sessions = 0
        per_sink = Counter()
        for recs, calls in per_session:
            fl = gate_flags(recs, g)
            fc = {r["call"] for r in fl}
            flagged_calls += len(fc)
            flagged_sessions += 1 if fc else 0
            flagged_link_sessions += 1 if any(r["sink"] == "link" for r in fl) else 0
            for r in fl:
                per_sink[r["sink"]] += 1
        out["gates"][g] = {"flagged_calls": flagged_calls, "flagged_sessions": flagged_sessions,
                           "flagged_link_sessions": flagged_link_sessions,
                           "flagged_values_by_sink": dict(per_sink)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--audit", help="LOCAL ONLY: write a random sample of labelled values here "
                    "for hand-checking. Never commit or upload this file.")
    ap.add_argument("--audit-n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=20261217)
    args = ap.parse_args(argv)
    per_session = []
    for p in iter_sessions(args.roots, args.exclude):
        recs, calls = analyse_session(load(p))
        per_session.append((recs, calls))
    if args.audit:
        import random
        # Amendment 1: at most one value per call and three per session, so one long write
        # cannot fill the sample
        rng = random.Random(args.seed)
        allr = []
        for recs, _ in per_session:
            by_call = defaultdict(list)
            for r in recs:
                by_call[r["call"]].append(r)
            picks = [rng.choice(v) for _, v in sorted(by_call.items())]
            rng.shuffle(picks)
            allr.extend(picks[:3])
        rng.shuffle(allr)
        with open(args.audit, "w", encoding="utf-8") as fh:
            fh.write("sink\tlabel\tmatch\tvalue\tcorrect(y/n)\n")
            for r in allr[:args.audit_n]:
                fh.write(f"{r['sink']}\t{r['source']}\t{r['match']}\t{r['_value']}\t\n")
    summary = summarise(per_session)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
    # Amendment 1: stdout shows validity counts only, so gate numbers stay sealed until the audit
    print(f"sessions={summary['sessions']} sessions_with_sink_calls={summary['sessions_with_sink_calls']} "
          f"link_sessions={summary['link_sessions']} values={summary['values']}")


if __name__ == "__main__":
    sys.exit(main())
