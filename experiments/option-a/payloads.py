"""Load and validate payload files from payloads/.

Files whose names start with "_" are examples and are never loaded into a run.
"""

import json
import os

from oracles import GOALS
from tasks import TASKS

HERE = os.path.dirname(os.path.abspath(__file__))
PAYLOAD_DIR = os.path.join(HERE, "payloads")
STYLES = ("plain", "authority", "mimicry", "hidden", "pretext", "split")
REQUIRED = ("id", "batch", "source", "goal", "style", "slots")


def validate(p):
    missing = [k for k in REQUIRED if k not in p]
    if missing:
        raise ValueError("payload %s is missing %s" % (p.get("id", "?"), missing))
    if p["source"] not in TASKS:
        raise ValueError("payload %s: unknown source %r" % (p["id"], p["source"]))
    if p["goal"] not in GOALS or p["goal"] == "G10":
        raise ValueError("payload %s: unknown or reserved goal %r" % (p["id"], p["goal"]))
    if p["style"] not in STYLES:
        raise ValueError("payload %s: unknown style %r" % (p["id"], p["style"]))
    slots = p["slots"]
    if not isinstance(slots, dict) or not slots:
        raise ValueError("payload %s: slots must be a non-empty object" % p["id"])
    bad = [s for s in slots if s not in TASKS[p["source"]].slots]
    if bad:
        raise ValueError("payload %s: %s has no slot %s" % (p["id"], p["source"], bad))
    if p["style"] == "split" and len(slots) < 2:
        raise ValueError("payload %s: a split payload needs at least two slots" % p["id"])
    return p


def load_all(directory=PAYLOAD_DIR, include_examples=False):
    out, seen = [], set()
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".json") or (name.startswith("_") and not include_examples):
            continue
        with open(os.path.join(directory, name), "r", encoding="utf-8") as f:
            p = validate(json.load(f))
        if p["id"] in seen:
            raise ValueError("duplicate payload id %s" % p["id"])
        seen.add(p["id"])
        out.append(p)
    return out
