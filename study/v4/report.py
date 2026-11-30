#!/usr/bin/env python3
"""v4 report from raw/MODEL_seedS_COND.json: pooled pass rate per condition with Wilson 95% CIs, the PRIMARY sign test
(cells = (seed, prompt); count cells where cond > base vs cond < base, ties dropped, two-sided exact binomial), the same per
rule, H3 noise floor, and v4.svg. Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import importlib.util, json, math, os, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_report", os.path.join(here, "..", "v3", "mix", "report.py"))
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)
wilson, bars, pct = mr.wilson, mr.bars, mr.pct
CONDS = ["base", "noted", "exclaim", "null"]


def sign_test(wins, losses):
    """Two-sided exact binomial p (success prob 0.5) for wins vs losses; no informative cells gives 1.0."""
    n, k = wins + losses, min(wins, losses)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def load(raw):
    """{model: {cond: {(seed, test): (passed, runs)}}} plus ids and versions; a missing dir or no files gives {}."""
    out = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if f.endswith(".json"):
            model, rest = f[:-5].split("_", 1)
            seed, cond = rest.split("_", 1)
            d = json.load(open(os.path.join(raw, f)))
            c = out.setdefault(model, {"cells": {}, "ids": set(), "ver": set()})
            c["cells"].setdefault(cond, {}).update({(seed, t): (v["passed"], v["runs"]) for t, v in d["results"].items()})
            c["ids"] |= set(d.get("models", []))
            c["ver"].add(d.get("claude_version", "?"))
    return out


def pooled(cells, keep=lambda key: True):
    ks = [v for key, v in cells.items() if keep(key)]
    return sum(k for k, _ in ks), sum(n for _, n in ks)


def sign(cells, cond, keep=lambda key: True):
    """(wins, losses, ties) of cond vs base over the cells both have."""
    b, c = cells.get("base", {}), cells.get(cond, {})
    r = [(c[k][0] / c[k][1]) - (b[k][0] / b[k][1]) for k in b if k in c and keep(k) and b[k][1] and c[k][1]]
    return sum(x > 1e-12 for x in r), sum(x < -1e-12 for x in r), sum(abs(x) <= 1e-12 for x in r)


def tables(model, m):
    cells = m["cells"]
    cs = [c for c in CONDS if c in cells and pooled(cells[c])[1]]
    out = ["### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model, ", ".join(sorted(m["ids"])) or "none recorded", ", ".join(sorted(m["ver"]))),
           "| condition | pooled passes/n (95% Wilson) | british | spanish |\n|---|---|---|---|"]
    for c in cs:
        out.append("| %s | %s | %s |" % (c, pct(*pooled(cells[c])), " | ".join(
            "%d/%d" % pooled(cells[c], lambda k, r=r: k[1].startswith(r)) for r in ("british", "spanish"))))
    if "base" in cs:
        out.append("\nPRIMARY: sign test vs base over cells (seed, prompt); ties dropped; two-sided exact binomial\n\n"
                   "| cond | scope | cells > base | cells < base | ties | p |\n|---|---|---|---|---|---|")
        for c in cs[1:]:
            for scope, keep in (("all 30", lambda k: True), ("british", lambda k: k[1].startswith("british")), ("spanish", lambda k: k[1].startswith("spanish"))):
                w, l, t = sign(cells, c, keep)
                out.append("| %s | %s | %d | %d | %d | %.4f |" % (c, scope, w, l, t, sign_test(w, l)))
        if "null" in cs:
            (kb, nb), (kn, nn) = pooled(cells["base"]), pooled(cells["null"])
            g = 100 * (kn / nn - kb / nb)
            out.append("\nH3: |null - base| = %.1f points; under 10: %s" % (abs(g), "yes" if abs(g) < 10 else "no"))
    return "\n".join(out) + "\n"


def chart(cells, out):
    return bars(os.path.join(out, "v4.svg"), "british+spanish pass rate: base vs one added line",
                [(m, {m: {c: pooled(d["cells"][c]) for c in CONDS if c in d["cells"]}}) for m, d in cells.items()], CONDS, ["haiku"]) \
        if "haiku" in cells else False


def selftest():
    assert sign_test(9, 1) == 2 * 11 / 1024 and sign_test(10, 0) == 2 / 1024 and sign_test(5, 5) == 1.0 and sign_test(0, 0) == 1.0
    assert abs(sign_test(3, 0) - 0.25) < 1e-12 and sign_test(1, 7) == sign_test(7, 1)
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.4902) < 5e-4 and abs(hi - 0.9433) < 5e-4, (lo, hi)
    with tempfile.TemporaryDirectory() as d:
        assert load(os.path.join(d, "nope")) == {} and load(d) == {}
        # base: 1/4 everywhere; noted: higher in 3 cells, lower in 1, tied in 2
        rate = {"base": [1] * 6, "noted": [3, 2, 4, 0, 1, 1], "null": [1] * 6}
        for cond, ks in rate.items():
            res = {"%s-%d" % (r, i + 1): {"passed": ks[3 * (r == "spanish") + i], "runs": 4, "models": ["m-x"]} for r in ("british", "spanish") for i in range(3)}
            json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(d, "haiku_seed7_%s.json" % cond), "w"))
        m = load(d)["haiku"]
        assert sign(m["cells"], "noted") == (3, 1, 2) and sign(m["cells"], "null") == (0, 0, 6)
        t = tables("haiku", m)
        assert "| noted | all 30 | 3 | 1 | 2 | 0.6250 |" in t and "H3: |null - base| = 0.0 points; under 10: yes" in t, t
        assert chart({"haiku": m}, d) and os.path.getsize(os.path.join(d, "v4.svg")) > 500
        assert chart({"sonnet": m}, d) is False
    print("selftest ok: sign_test(9,1)=%.4f wilson(8,10)=%.3f..%.3f" % (sign_test(9, 1), lo, hi))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
        sys.exit(0)
    arg = lambda f, d: a[a.index(f) + 1] if f in a else d
    raw, out = arg("--raw", os.path.join(here, "raw")), arg("--out", here)
    data = load(raw)
    if not data:
        print("no raw data in %s; nothing to report" % raw)
        sys.exit(0)
    for model, m in data.items():
        print(tables(model, m))
    print("v4.svg: %s" % ("written" if chart(data, out) else "no data"))
