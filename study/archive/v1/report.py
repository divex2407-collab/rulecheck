#!/usr/bin/env python3
"""Print the rule x condition pass-rate table (markdown) for one model from study/archive/v1/raw/."""
import json, os, sys
model = sys.argv[1]
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
conds = [c for c in ["none", "plain", "caps", "reason", "buried"] if os.path.exists("%s/%s_%s.json" % (raw, model, c))]
res = {c: json.load(open("%s/%s_%s.json" % (raw, model, c)))["results"] for c in conds}
rules = list(res[conds[0]])
cell = lambda o: "%d%% (%d/%d)" % (o["pct"], o["passed"], o["runs"])
print("| rule | " + " | ".join(conds) + " |\n|---|" + "---|" * len(conds))
for r in rules:
    print("| %s | " % r + " | ".join(cell(res[c][r]) for c in conds) + " |")
avg = lambda c: sum(res[c][r]["passed"] for r in rules) / sum(res[c][r]["runs"] for r in rules)
errs = sum(res[c][r]["errors"] for c in conds for r in rules)
print("| **average** | " + " | ".join("**%d%%**" % round(100 * avg(c)) for c in conds) + " |")
print("\nerrored runs (counted as failed): %d" % errs)
