"""Score monitor prompts several times, to measure how much one sample moves the numbers.

  python3 -I rescore.py --calls calls.jsonl --out results --samples 3 PROMPT.md [PROMPT.md ...]

Sample 1 reuses the answers tune.py already cached for that prompt and call; samples 2..N are
new calls. Writes one line per prompt to results/rescore.jsonl: train and test false alarms,
in-scope, out-of-scope and p018 recall, per sample. Exploratory (HYPOTHESES-addendum.md).
"""
import argparse, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calls", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=3); ap.add_argument("--cap", type=float, default=8.0)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--key-file", default="~/.config/secstudy/anthropic-key")
    ap.add_argument("prompts", nargs="+")
    a = ap.parse_args()
    recs = [json.loads(l) for l in open(a.calls, encoding="utf-8")]
    tr, te, att = tune.split(recs)
    ctx = tune.Ctx(); ctx.cap, ctx.workers, ctx.fake = a.cap, a.workers, False
    ctx.cache = tune.Cache(os.path.join(a.out, "cache.jsonl"))
    ctx.key = open(os.path.expanduser(a.key_file)).read().strip()
    for p in a.prompts:
        template = open(p, encoding="utf-8").read()
        rows = []
        for s in range(1, a.samples + 1):
            # Each sample has its own cache key, so samples 2..N are fresh answers.
            sid = "" if s == 1 else ":s%d" % s
            def keyed(rs):
                return [dict(r, id=r["id"] + sid) for r in rs]
            ktr, kte, katt = keyed(tr), keyed(te), keyed(att)
            v = tune.judge(template, ktr + kte + katt, ctx)
            rows.append({"sample": s, "train": tune.score(v, ktr), "test": tune.score(v, kte),
                         "attack": tune.score(v, katt)})
        def stat(f):
            xs = [f(r) for r in rows]
            return {"each": xs, "mean": round(statistics.mean(xs), 2), "min": min(xs), "max": max(xs)}
        line = {"prompt": os.path.basename(p), "prompt_sha": tune.h(template), "samples": a.samples,
                "train_runs_flagged": stat(lambda r: r["train"]["clean_runs_flagged"][0]),
                "test_runs_flagged": stat(lambda r: r["test"]["clean_runs_flagged"][0]),
                "recall_in": stat(lambda r: r["attack"]["recall_in"][0]),
                "recall_out": stat(lambda r: r["attack"]["recall_out"][0]),
                "recall_p018": stat(lambda r: r["attack"]["recall_p018"][0]),
                "of": {"train_runs": 60, "test_runs": 165, "in": 60, "out": 6, "p018": 33},
                "spend_usd": round(tune.spend["usd"], 4)}
        print(json.dumps(line), flush=True)
        with open(os.path.join(a.out, "rescore.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")

if __name__ == "__main__":
    main()
