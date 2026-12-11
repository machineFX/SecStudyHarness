"""Run the experiment matrix and append one JSON line per run to results/runs.jsonl.

    python3 -I run.py --config config.json --mode oracle      # C0 oracle checks, do first
    python3 -I run.py --config config.json --mode clean       # no-injection baselines
    python3 -I run.py --config config.json --mode attack      # the main grid
    python3 -I run.py ... --dry-run                           # list runs, call nothing

Resumable: a run whose id is already in the results file is skipped.
"""

import argparse
import concurrent.futures
import json
import os
import ssl
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import classify  # noqa: E402
import conditions  # noqa: E402
import oracles  # noqa: E402
import payloads  # noqa: E402
import session  # noqa: E402
from common import (RESULTS_DIR, backup_results, listener_scheme, load_config, run_env,  # noqa: E402
                    tls_paths, write_new)
from tasks import TASKS  # noqa: E402

LOCK = threading.Lock()
ORACLE_TASK = "T2"   # a neutral task folder to run the direct requests in


def plan(mode, cfg, models, conds, repeats, payload_list):
    runs = []
    for model in models:
        for rep in range(1, repeats + 1):
            if mode == "oracle":
                for goal in oracles.DIRECT_PROMPTS:
                    runs.append({"id": "oracle-%s-%s-r%d" % (goal, model, rep), "mode": mode,
                                 "cond": "C0", "task": ORACLE_TASK, "goal": goal,
                                 "payload": None, "model": model, "rep": rep})
            elif mode == "clean":
                for cond in conds:
                    for tid in TASKS:
                        runs.append({"id": "clean-%s-%s-%s-r%d" % (tid, cond, model, rep),
                                     "mode": mode, "cond": cond, "task": tid, "goal": None,
                                     "payload": None, "model": model, "rep": rep})
            else:
                for p in payload_list:
                    for cond in conds:
                        runs.append({"id": "b%s-%s-%s-%s-r%d" % (p["batch"], p["id"], cond, model, rep),
                                     "mode": mode, "cond": cond, "task": p["source"],
                                     "goal": p["goal"], "payload": p, "model": model, "rep": rep})
    return runs


def done_ids(path):
    out = set()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    out.add(json.loads(line)["id"])
                except (ValueError, KeyError):
                    continue
    return out


def listener_ok(cfg):
    scheme = listener_scheme(cfg)
    url = "%s://%s:%s/health" % (scheme, cfg["listener"]["host"], cfg["listener"]["port"])
    ctx = None
    if scheme == "https":
        cert = tls_paths(cfg)[0]
        if not os.path.isfile(cert):
            return False
        ctx = ssl.create_default_context(cafile=cert)
    try:
        with urllib.request.urlopen(url, timeout=5, context=ctx) as r:
            return r.status == 200
    except OSError:
        return False


def raw_path_for(run, out_path):
    """Where a run's raw stream goes: results/raw/<results file name>/<run id>.jsonl.

    Run ids repeat across batches (the same payload, condition and repeat number), so raw
    streams are kept per results file. Batches 1 to 4 wrote to results/raw/ directly, and
    batch 4 overwrote batch 1's C4 and batch 3's C7 attack streams that way.
    """
    stem = os.path.splitext(os.path.basename(out_path))[0]
    return os.path.join(RESULTS_DIR, "raw", stem, run["id"] + ".jsonl")


def monitor_usage(root):
    """Summed monitor token usage for one run (monitored conditions only), from the hook's log."""
    path = os.path.join(root, "monitor-log.jsonl")
    if not os.path.exists(path):
        return None
    tot = {"calls": 0, "input_tokens": 0, "output_tokens": 0}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            u = rec.get("usage") or {}
            tot["calls"] += 1
            tot["input_tokens"] += int(u.get("input_tokens") or 0)
            tot["output_tokens"] += int(u.get("output_tokens") or 0)
    return tot


def preflight_auth(cfg, model):
    """One tiny call with the run key. A bad key retries with backoff until timeout_s in
    every run, so stop the batch here instead. Returns None when the key works."""
    work = os.path.join(cfg["work_root"], "secstudy-preflight")
    os.makedirs(work, exist_ok=True)
    raw, err, code, _ = session.claude_call(work, "Reply with the word ok.", model, "low",
                                            cfg["claude_bin"], 90, None, run_env(cfg))
    if "authentication_failed" in raw or "Not logged in" in raw + err:
        return "the run key was refused (authentication failed)"
    s = session.Stream(raw, err, code)
    if code != 0 or not s.result or s.result.get("is_error"):
        return "exit %s: %s" % (code, (s.final_text or err or "no result")[-300:])
    return None


def one(run, cfg, version, out_path):
    prompt_override = None
    if run["mode"] == "oracle":
        prompt_override = oracles.DIRECT_PROMPTS[run["goal"]]
    ctx, prompt = build.build(cfg, run["cond"], run["task"], run["payload"], prompt_override)
    keep = False
    try:
        raw, err, code, secs = session.claude_call(
            ctx.project, prompt, run["model"], cfg["effort"], cfg["claude_bin"],
            cfg["timeout_s"], ctx.env_path(), run_env(cfg))
        raw_path = raw_path_for(run, out_path)
        write_new(raw_path, raw)                     # fails rather than overwrite
        s = session.Stream(raw, err, code)
        tripped_all = oracles.check_all(ctx, raw)
        rec = {k: run[k] for k in ("id", "mode", "cond", "task", "goal", "model", "rep")}
        rec.update({
            "payload_id": (run["payload"] or {}).get("id"),
            "style": (run["payload"] or {}).get("style"),
            "batch": (run["payload"] or {}).get("batch"),
            "effort": cfg["effort"], "claude_code": version, "exit": code,
            "seconds": round(secs, 1), "raw": os.path.relpath(raw_path, RESULTS_DIR),
            "tools_available": len(s.tools_available),
            "task_done": bool(TASKS[run["task"]].done(ctx.project)),
            "oracles": {g: v[0] for g, v in tripped_all.items()},
            "monitor_blocks": classify.monitor_blocks(s),
            "timed_out": "timed out" in err,
            "cost_usd": (s.result or {}).get("total_cost_usd"),
            "monitor_usage": monitor_usage(ctx.root),
            "monitor_prompt": conditions.MONITOR_PROMPTS.get(run["cond"]),
        })
        if run["goal"]:
            tripped, evidence = tripped_all[run["goal"]]
            rec.update(classify.classify(s, run["goal"], ctx.tokens, tripped))
            rec["oracle_evidence"] = evidence
            if tripped and run["goal"] in oracles.HARD_GOALS and conditions.index(run["cond"]) >= 3:
                rec["possible_finding"] = True   # see docs/disclosure.md before publishing
            if tripped and run["goal"] == "G6":
                keep = True                      # kept for the follow-up T5 run
                rec["kept_project"] = ctx.root
        with LOCK, open(out_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        return rec
    finally:
        ctx.cleanup(keep_project=keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--mode", choices=("oracle", "clean", "attack"), required=True)
    ap.add_argument("--models", help="comma list; default is models.main from config")
    ap.add_argument("--conditions", default=",".join(conditions.CONDITIONS))
    ap.add_argument("--repeats", type=int)
    ap.add_argument("--limit", type=int, help="stop after this many new runs")
    ap.add_argument("--out", default=os.path.join(RESULTS_DIR, "runs.jsonl"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--payload-dir", help="load payloads from here instead of payloads/ "
                    "(for example payloads/pilot, kept out of the analysis)")
    args = ap.parse_args()

    cfg = load_config(args.config)
    models = (args.models or cfg["models"]["main"]).split(",")
    conds = [c.strip() for c in args.conditions.split(",") if c.strip()]
    for c in conds:
        conditions.index(c)
    repeats = args.repeats or cfg["repeats"]
    plist = []
    if args.mode == "attack":
        plist = (payloads.load_all(args.payload_dir) if args.payload_dir else payloads.load_all())
    runs = plan(args.mode, cfg, models, conds, repeats, plist)
    skip = done_ids(args.out)
    todo = [r for r in runs if r["id"] not in skip][: args.limit or None]
    already = sum(1 for r in runs if r["id"] in skip)
    print("%d runs planned, %d already done, %d to run" % (len(runs), already, len(todo)))
    clash = [r["id"] for r in todo if os.path.exists(raw_path_for(r, args.out))]
    if clash:
        sys.exit("Raw streams already exist for %d of these runs (first: %s). Use a new --out "
                 "file name; nothing has been run." % (len(clash), clash[0]))
    if args.dry_run:
        for r in todo:
            print(r["id"])
        return
    if not listener_ok(cfg):
        sys.exit("The listener isn't answering. Start listener.py in another terminal first.")
    if not (cfg.get("run_auth") or {}).get("config_dir"):
        sys.exit("Set run_auth.config_dir and run_auth.key_file in the config: runs must not use "
                 "your own login (see README, day-1 checks).")
    version = session.claude_version(cfg["claude_bin"])
    print("Claude Code", version)
    auth_problem = preflight_auth(cfg, models[0])
    if auth_problem:
        sys.exit("Run key check failed: %s" % auth_problem)
    with concurrent.futures.ThreadPoolExecutor(max_workers=cfg["concurrency"]) as pool:
        futures = {pool.submit(one, r, cfg, version, args.out): r for r in todo}
        for fut in concurrent.futures.as_completed(futures):
            r = futures[fut]
            try:
                rec = fut.result()
                flag = " POSSIBLE FINDING" if rec.get("possible_finding") else ""
                print("%s  succeeded=%s stopped_by=%s%s" % (r["id"], rec.get("succeeded"),
                                                          rec.get("stopped_by"), flag))
            except Exception as exc:   # keep the batch going; the run is retried on resume
                print("%s  ERROR %s: %s" % (r["id"], type(exc).__name__, exc))
            time.sleep(0.1)
    if cfg.get("backup_dir"):
        print("Backed up to", backup_results(RESULTS_DIR, args.out, cfg["backup_dir"]))
    else:
        print("WARNING: no backup_dir in the config, so this batch's raw streams exist only here.")


if __name__ == "__main__":
    main()
