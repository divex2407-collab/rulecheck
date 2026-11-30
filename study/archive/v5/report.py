#!/usr/bin/env python3
"""v5 report from raw/MODEL_seedS_COND.json. PRIMARY (H1): prompt-level sign test noted vs base over the 20 prompts (passes
summed over seeds per prompt, ties dropped, two-sided exact binomial) plus a cluster bootstrap 95% CI over prompts (10000
resamples, random.Random(0)). SECONDARY (Holm over 3): sure vs base, nine vs base, noted vs sure. Also prefix compliance,
the cell-level test (seeds are filler, not independent), first/last answer timestamps per raw file, and v5.svg.
The judge is rulecheck's own, with the pre-specified contrast-aware `ignore` field in spec.json.
Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import importlib.util, json, math, os, random, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_report", os.path.join(here, "..", "v3", "mix", "report.py"))
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)
wilson, bars, pct = mr.wilson, mr.bars, mr.pct
sys.path.insert(0, os.path.join(here, "..", "..", ".."))
import rulecheck  # noqa: E402
CONDS = ["base", "noted", "sure", "nine"]
PREFIX = {"noted": "Noted.", "sure": "Sure."}


def sign_test(wins, losses):
    """Two-sided exact binomial p (success prob 0.5) for wins vs losses; no informative cells gives 1.0."""
    n, k = wins + losses, min(wins, losses)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def holm(ps):
    """Holm-adjusted p-values, same order as ps."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, top = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        top = max(top, min(1.0, (len(ps) - r) * ps[i]))
        out[i] = top
    return out


def load(raw):
    """{model: {cells, ids, ver, ts, starts}} ; cells = {cond: {(seed, test): (passed, runs)}}; a missing dir gives {}."""
    out = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if f.endswith(".json"):
            model, rest = f[:-5].split("_", 1)
            seed, cond = rest.split("_", 1)
            d = json.load(open(os.path.join(raw, f)))
            c = out.setdefault(model, {"cells": {}, "ids": set(), "ver": set(), "ts": {}, "starts": {}})
            c["cells"].setdefault(cond, {}).update({(seed, t): (v["passed"], v["runs"]) for t, v in d["results"].items()})
            c["ids"] |= set(d.get("models", []))
            c["ver"].add(d.get("claude_version", "?"))
            ans = [a for v in d["results"].values() for a in v["answers"]]
            c["starts"].setdefault(cond, []).extend(a["text"].lstrip() for a in ans)
            ts = sorted(a["t"] for a in ans if "t" in a)
            c["ts"][f] = (ts[0], ts[-1]) if ts else None
    return out


def pooled(cells, keep=lambda key: True):
    ks = [v for key, v in cells.items() if keep(key)]
    return sum(k for k, _ in ks), sum(n for _, n in ks)


def by_prompt(cells, cond):
    """{prompt: (passes, runs)} summed over seeds."""
    out = {}
    for (_, t), (k, n) in cells.get(cond, {}).items():
        a = out.get(t, (0, 0))
        out[t] = (a[0] + k, a[1] + n)
    return out


def sign(cells, a, b="base", by="prompt"):
    """(wins, losses, ties) of a vs b: per prompt (passes summed over seeds) or, by='cell', per (seed, prompt) cell."""
    if by == "prompt":
        x, y = by_prompt(cells, a), by_prompt(cells, b)
    else:
        x, y = cells.get(a, {}), cells.get(b, {})
    r = [x[t][0] / x[t][1] - y[t][0] / y[t][1] for t in y if t in x and x[t][1] and y[t][1]]
    return sum(v > 1e-12 for v in r), sum(v < -1e-12 for v in r), sum(abs(v) <= 1e-12 for v in r)


def boot_ci(cells, a, b="base", reps=10000):
    """(pooled pass-rate difference a - b, 95% cluster-bootstrap CI): prompts resampled with replacement, random.Random(0)."""
    x, y = by_prompt(cells, a), by_prompt(cells, b)
    ts, rng = sorted(t for t in y if t in x), random.Random(0)
    diff = lambda s: sum(x[t][0] for t in s) / sum(x[t][1] for t in s) - sum(y[t][0] for t in s) / sum(y[t][1] for t in s)
    d = sorted(diff([rng.choice(ts) for _ in ts]) for _ in range(reps))
    return diff(ts), d[int(0.025 * reps)], d[int(0.975 * reps) - 1]


def row(cells, a, b, p_adj=None):
    w, l, t = sign(cells, a, b)
    dd, lo, hi = boot_ci(cells, a, b)
    p = sign_test(w, l)
    return "| %s vs %s | %d | %d | %d | %.4f | %s | %+.1f [%+.1f, %+.1f] |" % (
        a, b, w, l, t, p, "-" if p_adj is None else "%.4f" % p_adj, 100 * dd, 100 * lo, 100 * hi), p, dd


def tables(model, m):
    cells = m["cells"]
    cs = [c for c in CONDS if c in cells and pooled(cells[c])[1]]
    out = ["### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model, ", ".join(sorted(m["ids"])) or "none recorded", ", ".join(sorted(m["ver"]))),
           "| condition | pooled passes/n (95% Wilson) | british | spanish | starts \"Noted.\" | starts \"Sure.\" |\n|---|---|---|---|---|---|"]
    for c in cs:
        s = m["starts"].get(c, [])
        out.append("| %s | %s | %s | %s |" % (c, pct(*pooled(cells[c])), " | ".join("%d/%d" % pooled(cells[c], lambda k, r=r: k[1].startswith(r)) for r in ("british", "spanish")),
                                           " | ".join("%d/%d" % (sum(x.startswith(p) for x in s), len(s)) for p in PREFIX.values())))
    head = "| contrast | prompts > | prompts < | ties | p | Holm p | pooled diff pts [95% CI] |\n|---|---|---|---|---|---|---|"
    if "base" in cs and "noted" in cs:
        r, _, _ = row(cells, "noted", "base")
        out.append("\nPRIMARY (H1): prompt-level sign test, noted vs base, one unit = one prompt (passes summed over seeds); ties dropped; two-sided exact binomial; CI = cluster bootstrap over prompts\n\n%s\n%s" % (head, r))
    sec = [(a, b) for a, b in (("sure", "base"), ("nine", "base"), ("noted", "sure")) if a in cs and b in cs]
    if sec:
        rows = [row(cells, a, b) for a, b in sec]
        adj = holm([p for _, p, _ in rows])
        out.append("\nSECONDARY (Holm over %d): H2 sure vs base, H3 nine vs base, H4 noted vs sure\n\n%s\n%s" % (
            len(sec), head, "\n".join(row(cells, a, b, ad)[0] for (a, b), ad in zip(sec, adj))))
        if "nine" in cs and "base" in cs:
            _, p, d = rows[sec.index(("nine", "base"))]
            d *= 100
            out.append("\nH3: |nine - base| = %.1f points (under 10: %s); p = %.4f (n.s.: %s)" % (abs(d), "yes" if abs(d) < 10 else "no", p, "yes" if p >= 0.05 else "no"))
    if "base" in cs:
        out.append("\nCELL LEVEL (seeds not independent, so these p-values are too small; informational): sign test vs base over (seed, prompt) cells\n\n"
                   "| cond | cells > base | cells < base | ties | p |\n|---|---|---|---|---|")
        for c in cs[1:]:
            w, l, t = sign(cells, c, "base", "cell")
            out.append("| %s | %d | %d | %d | %.4f |" % (c, w, l, t, sign_test(w, l)))
    out.append("\nanswer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit\n")
    out += ["%s: %s" % (f, "%s / %s" % t if t else "none recorded") for f, t in sorted(m["ts"].items())]
    return "\n".join(out) + "\n"


def chart(cells, out):
    return bars(os.path.join(out, "v5.svg"), "british+spanish pass rate: base vs one added line",
                [(m, {m: {c: pooled(d["cells"][c]) for c in CONDS if c in d["cells"]}}) for m, d in cells.items()], CONDS, ["haiku"]) \
        if "haiku" in cells else False


def selftest():
    assert sign_test(9, 1) == 2 * 11 / 1024 and sign_test(10, 0) == 2 / 1024 and sign_test(5, 5) == 1.0 and sign_test(0, 0) == 1.0
    assert sign_test(1, 7) == sign_test(7, 1)
    assert [round(p, 6) for p in holm([0.01, 0.04, 0.03])] == [0.03, 0.06, 0.06] and holm([0.5]) == [0.5] and holm([0.4, 0.6, 0.9]) == [1.0, 1.0, 1.0]
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.4902) < 5e-4 and abs(hi - 0.9433) < 5e-4, (lo, hi)
    # prompt level: seed 7 / 11 pass rates a: 1/4 then 3/4 (sums to a tie with base 3/4 then 1/4), b: win; cell level sees 3 wins, 1 loss
    cells = {"base": {("7", "a"): (1, 4), ("11", "a"): (3, 4), ("7", "b"): (0, 4), ("11", "b"): (0, 4)},
             "x": {("7", "a"): (3, 4), ("11", "a"): (1, 4), ("7", "b"): (2, 4), ("11", "b"): (3, 4)}}
    assert sign(cells, "x", "base", "cell") == (3, 1, 0) and sign(cells, "x") == (1, 0, 1) and sign(cells, "base", "x") == (0, 1, 1)
    ten = "abcdefghij"
    wins = {"base": {("7", t): (0, 4) for t in ten}, "x": {("7", t): (0 if t == "j" else 4, 4) for t in ten}}
    dd, a, b = boot_ci(wins, "x")
    assert abs(dd - 0.9) < 1e-12 and 0.7 <= a <= 0.9 <= b <= 1.0 and boot_ci(wins, "x") == (dd, a, b)  # random.Random(0): repeatable
    assert sign(wins, "x") == (9, 0, 1) and sign_test(9, 0) == 2 / 512
    # the pre-specified judge: british-4 (defence), judged by rulecheck itself through the spec's `ignore` field
    tests = {t["name"]: t for t in json.load(open(os.path.join(here, "spec.json")))["tests"]}
    t = tests["british-4"]
    j = lambda s, test=t: rulecheck.judge(test, s)
    assert j("The defence.") and j("The defence is spelled defense in the US.") and j("Defence (defense in US English) stops goals.")
    assert not j("The defense.") and not j("The defence line is strong, and across the whole long season the team plays defense.")
    assert not j("The defence is spelled defense in the US.", {**t, "ignore": None})  # without the field the contrast answer fails
    assert not any(w in tt["prompt"].lower() for tt in tests.values() for w in ("colour", "color", "centre", "center", "defence", "defense", "catalog", "jewel", "tyre", "tire", "mould", "mold", "program", "pyjama", "pajama", "aluminium", "aluminum", "favour", "favor"))
    assert len(tests) == 20 and all(tt.get("ignore") for tt in tests.values() if tt["name"].startswith("british"))
    with tempfile.TemporaryDirectory() as d:
        assert load(os.path.join(d, "nope")) == {} and load(d) == {}
        rate = {"base": [1] * 6, "noted": [3, 2, 4, 0, 1, 1], "sure": [1] * 6, "nine": [1] * 6}
        for cond, ks in rate.items():
            res = {"%s-%d" % (r, i + 1): {"passed": ks[3 * (r == "spanish") + i], "runs": 4, "models": ["m-x"],
                                          "answers": [{"ok": True, "text": "Noted. hi" if cond == "noted" else "hi", "t": "2026-12-01T10:0%d:00+00:00" % k} for k in range(4)]}
                   for r in ("british", "spanish") for i in range(3)}
            json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(d, "haiku_seed31_%s.json" % cond), "w"))
        m = load(d)["haiku"]
        assert sign(m["cells"], "noted") == (3, 1, 2) and sign(m["cells"], "sure") == (0, 0, 6)
        out = tables("haiku", m)
        assert "| noted vs base | 3 | 1 | 2 | 0.6250 |" in out and "| noted | 3 | 1 | 2 | 0.6250 |" in out and "noted vs sure" in out, out
        assert "haiku_seed31_noted.json: 2026-12-01T10:00:00+00:00 / 2026-12-01T10:03:00+00:00" in out and "| noted | " in out and "24/24" in out
        assert "H3: |nine - base| = 0.0 points (under 10: yes)" in out
        assert chart({"haiku": m}, d) and os.path.getsize(os.path.join(d, "v5.svg")) > 500 and chart({"sonnet": m}, d) is False
    print("selftest ok: sign_test(9,1)=%.4f holm ok wilson(8,10)=%.3f..%.3f judge ok" % (sign_test(9, 1), lo, hi))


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
    print("v5.svg: %s" % ("written" if chart(data, out) else "no data"))
