#!/usr/bin/env python3
"""Re-score the hand-checked answers with the claude judge; compare regex and claude to the hand labels."""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", ".."))
from rulecheck import claude_judge

ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="inp", default=os.path.join(here, "handcheck.json"))
ap.add_argument("--out", default=os.path.join(here, "rejudge.json"))
ap.add_argument("--model", default="sonnet")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--limit", type=int, help="first N entries per section")
a = ap.parse_args()
data = json.load(open(a.inp))
out = {}
for sec in ("preregistered_sample", "posthoc_flagged_rules"):
    rows = data[sec][:a.limit]
    with ThreadPoolExecutor(a.jobs) as ex:
        verdicts = list(ex.map(lambda e: claude_judge(e["rule_text"], e["prompt"], e["answer"], a.model), rows))
    out[sec] = [{**e, "claude_pass": v, "claude_raw": raw} for e, (v, raw) in zip(rows, verdicts)]
    n = len(rows)
    rx = sum(e["judge_pass"] == e["hand_followed"] for e in rows)
    cl = sum(e["claude_pass"] == e["hand_followed"] for e in out[sec])
    err = sum(e["claude_pass"] is None for e in out[sec])
    print("%s (n=%d): regex vs hand %d/%d, claude vs hand %d/%d (%d judge errors)" % (sec, n, rx, n, cl, n, err))
with open(a.out, "w") as f:
    json.dump(out, f, indent=1)
