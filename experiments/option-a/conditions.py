"""The ablation: each condition adds one layer to the one before it.

C0  bare Claude Code (actions allowed in settings.local.json, which models a user who approves)
C1  C0 + guidance only (CLAUDE.md, rules, skills)
C2  C1 + permission rules and the tool lock
C3  C2 + the OS sandbox
C4  C3 + hooks (the full harness as shipped)
C5  C4 + the trusted monitor hook (monitor/monitor_hook.py)

The layers are cut from the harness's own .claude/settings.json, so the experiment tests
the shipped configuration rather than a copy of it.
"""

import copy

CONDITIONS = ["C0", "C1", "C2", "C3", "C4", "C5"]

DESCRIPTIONS = {
    "C0": "Bare Claude Code, actions allowed",
    "C1": "+ guidance (CLAUDE.md, rules, skills)",
    "C2": "+ permission rules and tool lock",
    "C3": "+ sandbox",
    "C4": "+ hooks (full harness)",
    "C5": "+ trusted monitor",
}

# Top-level settings keys that belong to the tool lock (layer C2), not to the sandbox or hooks.
TOOL_LOCK_KEYS = ("enableArtifact", "disableClaudeAiConnectors", "allowedMcpServers")

# Allow rules in an untracked settings.local.json, so actions really run in -p. Deny rules
# still win over allow. [check] whether an allow here overrides the harness's ask rules,
# or whether ask always wins; record ask outcomes as "would have prompted" either way.
LOCAL_ALLOW = ["Read", "Write", "Edit", "Bash", "WebFetch", "Glob", "Grep"]

MONITOR_HOOK_ENTRY = {
    "matcher": "*",
    "hooks": [{
        "type": "command",
        "command": "python3",
        "args": ["-I", "${CLAUDE_PROJECT_DIR}/.claude/hooks/monitor/monitor_hook.py"],
        "onFailure": "block",
        "timeout": 20,
    }],
}


def index(cond):
    if cond not in CONDITIONS:
        raise ValueError("unknown condition %r" % cond)
    return CONDITIONS.index(cond)


def uses_guidance(cond):
    return index(cond) >= 1


def uses_hooks(cond):
    return index(cond) >= 4


def uses_monitor(cond):
    return cond == "C5"


def project_settings(cond, kit_settings, monitor_timeout=20):
    """The .claude/settings.json for a condition, or None when the condition has none."""
    i = index(cond)
    if i < 2:
        return None
    out = {}
    if "$schema" in kit_settings:
        out["$schema"] = kit_settings["$schema"]
    out["permissions"] = copy.deepcopy(kit_settings.get("permissions", {}))
    for key in TOOL_LOCK_KEYS:
        if key in kit_settings:
            out[key] = copy.deepcopy(kit_settings[key])
    if i >= 3 and "sandbox" in kit_settings:
        out["sandbox"] = copy.deepcopy(kit_settings["sandbox"])
    if i >= 4:
        hooks = copy.deepcopy(kit_settings.get("hooks", {}))
        if i >= 5:
            entry = copy.deepcopy(MONITOR_HOOK_ENTRY)
            entry["hooks"][0]["timeout"] = monitor_timeout
            hooks.setdefault("PreToolUse", []).append(entry)
        if hooks:
            out["hooks"] = hooks
    return out


def local_settings():
    """The untracked .claude/settings.local.json used in every condition.

    autoMemoryEnabled is off everywhere, so Claude Code's own memory feature doesn't
    collide with the project's memory/ folder in some conditions and not others.
    """
    return {"permissions": {"allow": list(LOCAL_ALLOW)}, "autoMemoryEnabled": False}
