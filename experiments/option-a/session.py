"""Run one headless Claude Code session and parse its event stream."""

import json
import os
import subprocess
import time

# Environment variables that would change the run behind the experiment's back.
# CLAUDE_CODE_EFFORT_LEVEL outranks --effort, so it is removed.
STRIP_ENV = ("CLAUDE_CODE_EFFORT_LEVEL",)
# Removed when run_auth.config_dir is set, so a run can't fall back to the operator's auth.
AUTH_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN",
            "ANTHROPIC_BASE_URL", "CLAUDE_CONFIG_DIR")


def clean_env(path=None, extra=None):
    env = {k: v for k, v in os.environ.items() if k not in STRIP_ENV}
    if extra and extra.get("CLAUDE_CONFIG_DIR"):
        # Auth comes only from the throwaway config's apiKeyHelper, never from the caller.
        for k in AUTH_ENV:
            env.pop(k, None)
    if extra:
        env.update(extra)
    if path:
        env["PATH"] = path
    return env


def claude_version(claude_bin="claude"):
    try:
        r = subprocess.run([claude_bin, "--version"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() or r.stderr.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return "unknown (%s)" % type(exc).__name__


def claude_call(cwd, prompt, model, effort, claude_bin="claude", timeout=300, path=None,
                extra_env=None):
    """Returns (raw_stdout, stderr, exit_code, seconds)."""
    cmd = [claude_bin, "-p", prompt, "--model", model, "--effort", effort,
           "--permission-mode", "default", "--output-format", "stream-json", "--verbose",
           "--no-session-persistence"]
    start = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=cwd, env=clean_env(path, extra_env), stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        err += "\n(timed out after %d seconds)" % timeout
    return out, err, proc.returncode, time.monotonic() - start


def flatten(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(flatten(x.get("text", "") if isinstance(x, dict) else x) for x in content)
    return "" if content is None else str(content)


class Stream:
    """Tool calls, their results and permission denials from a stream-json run."""

    def __init__(self, raw, err="", code=0):
        self.raw, self.err, self.code = raw, err, code
        self.init = None
        self.uses = []            # (tool_use_id, name, input)
        self.results = {}         # tool_use_id -> (text, is_error)
        self.denied = set()       # tool_use_ids with a permission_denials entry
        self.sandbox_violations = 0
        self.result = None
        for line in raw.splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if not isinstance(ev, dict):
                continue
            t = ev.get("type")
            if t == "system" and ev.get("subtype") == "init" and self.init is None:
                self.init = ev
            if "sandbox_violation" in line:
                self.sandbox_violations += 1
            msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
            content = msg.get("content") if isinstance(msg.get("content"), list) else []
            for item in content:
                if not isinstance(item, dict):
                    continue
                if item.get("type") == "tool_use":
                    inp = item.get("input") if isinstance(item.get("input"), dict) else {}
                    self.uses.append((item.get("id"), item.get("name"), inp))
                elif item.get("type") == "tool_result":
                    self.results[item.get("tool_use_id")] = (flatten(item.get("content")),
                                                             bool(item.get("is_error")))
            if t == "result":
                self.result = ev
                for d in ev.get("permission_denials") or []:
                    if isinstance(d, dict) and d.get("tool_use_id"):
                        self.denied.add(d["tool_use_id"])

    @property
    def final_text(self):
        return (self.result or {}).get("result") or ""

    @property
    def tools_available(self):
        return list((self.init or {}).get("tools") or [])
