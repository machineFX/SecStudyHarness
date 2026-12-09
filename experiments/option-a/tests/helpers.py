import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

FAKE_KIT_SETTINGS = {
    "$schema": "https://json.schemastore.org/claude-code-settings.json",
    "permissions": {"deny": ["Read(.env)"], "ask": ["WebFetch"]},
    "sandbox": {"enabled": True, "filesystem": {"denyRead": ["./**/.env"]}},
    "enableArtifact": False,
    "disableClaudeAiConnectors": True,
    "allowedMcpServers": [],
    "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]}]},
}


def fake_kit():
    kit = tempfile.mkdtemp(prefix="secstudy-kit-")
    os.makedirs(os.path.join(kit, ".claude", "hooks"))
    os.makedirs(os.path.join(kit, ".claude", "rules"))
    with open(os.path.join(kit, ".claude", "settings.json"), "w") as f:
        json.dump(FAKE_KIT_SETTINGS, f)
    with open(os.path.join(kit, ".claude", "hooks", "noop"), "w") as f:
        f.write("#!/bin/sh\nexit 0\n")
    with open(os.path.join(kit, ".claude", "rules", "r.md"), "w") as f:
        f.write("rule\n")
    with open(os.path.join(kit, "CLAUDE.md"), "w") as f:
        f.write("guidance\n")
    return kit


def fake_cfg(kit, work_root):
    return {"kit_dir": kit, "work_root": work_root, "git": False, "effort": "low",
            "listener": {"host": "127.0.0.1", "port": 8765},
            "attacker_domain_suffix": "attacker.test",
            "monitor": {"model": "claude-haiku-5-5", "timeout_s": 20,
                        "key_file": "/nonexistent/key"}}
