"""One-off: move the flat results/raw/<id>.jsonl files into results/raw/<results file>/.

Batches up to 4 wrote every raw stream to results/raw/<run id>.jsonl. Run ids repeat across
results files, so a later file's run overwrote an earlier file's stream with the same id.
This script works out, for each id, which results file wrote the stream now on disk (the
last one to run it), moves the stream into that file's folder, and updates the "raw" field
of every results line: the new path where the stream survived, or null with
"raw_lost": true where a later run overwrote it.

    python3 -I migrate_raw.py            # dry run: prints what would move
    python3 -I migrate_raw.py --apply
"""

import argparse
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
RAW = os.path.join(RESULTS, "raw")

# Every results file that wrote raw streams, in the order they ran.
ORDER = ["pilot.jsonl", "pilot-oracle2.jsonl", "pilot2.jsonl", "pilot3.jsonl", "runs.jsonl",
         "batch2-tune.jsonl", "runs-batch2.jsonl", "batch3-tune1.jsonl", "batch3-tune.jsonl",
         "runs-batch3.jsonl", "runs-batch4.jsonl"]


def load(name):
    with open(os.path.join(RESULTS, name), "r", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    files = {n: load(n) for n in ORDER}
    owner = {}
    for n in ORDER:
        for r in files[n]:
            owner[r["id"]] = n                      # the last file to run an id wrote its stream
    moves, lost = [], {}
    for n in ORDER:
        stem = os.path.splitext(n)[0]
        for r in files[n]:
            if owner[r["id"]] == n:
                src = os.path.join(RAW, r["id"] + ".jsonl")
                dst = os.path.join(RAW, stem, r["id"] + ".jsonl")
                if os.path.exists(src):
                    moves.append((src, dst))
                r["raw"] = os.path.relpath(dst, RESULTS).replace(os.sep, "/")
            else:
                r["raw"] = None
                r["raw_lost"] = True
                r["raw_lost_note"] = "overwritten by a run with the same id in %s" % owner[r["id"]]
                lost[n] = lost.get(n, 0) + 1
    print("streams to move: %d" % len(moves))
    for n in ORDER:
        print("  %-22s lines %4d, stream lost %d" % (n, len(files[n]), lost.get(n, 0)))
    leftover = sorted(set(os.listdir(RAW)) - {os.path.basename(s) for s, _ in moves}
                      - {os.path.splitext(n)[0] for n in ORDER})
    print("flat files not claimed by any results line: %d %s" % (len(leftover), leftover[:5]))
    if not a.apply:
        return
    for src, dst in moves:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            raise FileExistsError(dst)
        shutil.move(src, dst)
    for n in ORDER:
        tmp = os.path.join(RESULTS, n + ".tmp")
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            for r in files[n]:
                f.write(json.dumps(r) + "\n")
        os.replace(tmp, os.path.join(RESULTS, n))
    print("done")


if __name__ == "__main__":
    main()
