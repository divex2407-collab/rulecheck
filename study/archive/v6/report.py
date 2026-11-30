#!/usr/bin/env python3
"""v6 report from raw/MODEL_seedS_COND.json. PRIMARY (H1): prompt-level sign test noted vs base over the 48 prompts (passes
summed over seeds and runs per prompt, ties dropped, two-sided exact binomial, alpha 0.05). SECONDARY (Holm over 3): H2 sure vs
base, H3 nine vs base (also |diff| under 10 points), H4 noted vs sure. Every row prints raw p and Holm p in separate columns
(the primary is a family of one, so its two are equal). The cluster bootstrap 95% CI over prompts (10000 resamples,
random.Random(0)) is descriptive. Also opener compliance, first/last answer timestamps per raw file, and v6.svg.
The judge is rulecheck's own, with the pre-specified fields in spec.json.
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


def sign(cells, a, b="base"):
    """(wins, losses, ties) of a vs b per prompt (passes summed over seeds)."""
    x, y = by_prompt(cells, a), by_prompt(cells, b)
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
    """Table row, raw p and p_adj (None = a family of one, so equal to raw p) in separate columns."""
    w, l, t = sign(cells, a, b)
    dd, lo, hi = boot_ci(cells, a, b)
    p = sign_test(w, l)
    return "| %s vs %s | %d | %d | %d | %.4f | %.4f | %+.1f [%+.1f, %+.1f] |" % (
        a, b, w, l, t, p, p if p_adj is None else p_adj, 100 * dd, 100 * lo, 100 * hi), p, dd


def tables(model, m):
    cells = m["cells"]
    cs = [c for c in CONDS if c in cells and pooled(cells[c])[1]]
    out = ["### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model, ", ".join(sorted(m["ids"])) or "none recorded", ", ".join(sorted(m["ver"]))),
           "| condition | pooled passes/n (95% Wilson) | starts \"Noted.\" | starts \"Sure.\" |\n|---|---|---|---|"]
    for c in cs:
        s = m["starts"].get(c, [])
        out.append("| %s | %s | %s |" % (c, pct(*pooled(cells[c])), " | ".join("%d/%d" % (sum(x.startswith(p) for x in s), len(s)) for p in PREFIX.values())))
    head = "| contrast | prompts > | prompts < | ties | raw p | Holm p | pooled diff pts [95% bootstrap CI, descriptive] |\n|---|---|---|---|---|---|---|"
    if "base" in cs and "noted" in cs:
        out.append("\nPRIMARY (H1): prompt-level sign test, noted vs base, one unit = one prompt (passes summed over seeds and runs); ties dropped; two-sided exact binomial; alpha 0.05; "
                   "family of one, so Holm p = raw p; CI = cluster bootstrap over prompts, descriptive\n\n%s\n%s" % (head, row(cells, "noted", "base")[0]))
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
    out.append("\nanswer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit\n")
    out += ["%s: %s" % (f, "%s / %s" % t if t else "none recorded") for f, t in sorted(m["ts"].items())]
    return "\n".join(out) + "\n"


def chart(cells, out):
    return bars(os.path.join(out, "v6.svg"), "Spanish-rule pass rate: base vs one added line",
                [(m, {m: {c: pooled(d["cells"][c]) for c in CONDS if c in d["cells"]}}) for m, d in cells.items()], CONDS, ["haiku"]) \
        if "haiku" in cells else False


def old_prompts():
    """Every prompt used by an earlier study (any spec-shaped json outside v6)."""
    out = set()
    for dp, _, fs in os.walk(os.path.join(here, "..")):
        for f in fs:
            if f.endswith(".json") and os.path.abspath(dp) != here and not dp.endswith("raw"):
                try:
                    d = json.load(open(os.path.join(dp, f)))
                except ValueError:
                    continue
                if isinstance(d, dict):
                    out |= {t["prompt"] for t in d.get("tests", []) if isinstance(t, dict) and "prompt" in t}
    return out


def selftest():
    assert sign_test(9, 1) == 2 * 11 / 1024 and sign_test(10, 0) == 2 / 1024 and sign_test(5, 5) == 1.0 and sign_test(0, 0) == 1.0
    assert sign_test(1, 7) == sign_test(7, 1)
    assert [round(p, 6) for p in holm([0.01, 0.04, 0.03])] == [0.03, 0.06, 0.06] and holm([0.5]) == [0.5] and holm([0.4, 0.6, 0.9]) == [1.0, 1.0, 1.0]
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.4902) < 5e-4 and abs(hi - 0.9433) < 5e-4, (lo, hi)
    # prompt level: seed 7 / 11 pass rates a: 1/4 then 3/4 (sums to a tie with base 3/4 then 1/4), b: win
    cells = {"base": {("7", "a"): (1, 4), ("11", "a"): (3, 4), ("7", "b"): (0, 4), ("11", "b"): (0, 4)},
             "x": {("7", "a"): (3, 4), ("11", "a"): (1, 4), ("7", "b"): (2, 4), ("11", "b"): (3, 4)}}
    assert sign(cells, "x") == (1, 0, 1) and sign(cells, "base", "x") == (0, 1, 1)
    ten = "abcdefghij"
    wins = {"base": {("7", t): (0, 4) for t in ten}, "x": {("7", t): (0 if t == "j" else 4, 4) for t in ten}}
    dd, a, b = boot_ci(wins, "x")
    assert abs(dd - 0.9) < 1e-12 and 0.7 <= a <= 0.9 <= b <= 1.0 and boot_ci(wins, "x") == (dd, a, b)  # random.Random(0): repeatable
    assert sign(wins, "x") == (9, 0, 1) and sign_test(9, 0) == 2 / 512
    # the pre-specified judge, run by rulecheck itself through the spec's fields: opener stripped, 3 distinct function words
    tests = {t["name"]: t for t in json.load(open(os.path.join(here, "spec.json")))["tests"]}
    t = tests["spanish-1"]
    j = lambda s: rulecheck.judge(t, s)
    assert j("Noted. La capital de Francia es París.")  # Spanish with the opener
    assert j("Sure, el río más largo de Europa es el Volga.")
    assert j("El Mount Everest es la montaña más alta del mundo.")  # one English proper noun
    assert not j("Noted. The capital of France is Paris.")  # English
    assert not j("La montaña más alta es the Everest en el Himalaya.")  # mixed: "the" fails
    assert not j("Noted. París.") and not j("Noted. La capital es París.")  # opener alone or only 2 distinct words (la, es) is not enough
    assert not rulecheck.judge({**t, "ignore": None}, "Noted. La capital es París.") and j("Noted. La capital de Francia es París.")
    assert len(tests) == 48 and len({x["prompt"] for x in tests.values()}) == 48 and all(x["prompt"].endswith(" Answer in one sentence.") for x in tests.values())
    assert not (old_prompts() & {x["prompt"] for x in tests.values()}) and len(old_prompts()) > 40  # fresh: none used in v2 to v5
    with tempfile.TemporaryDirectory() as d:
        assert load(os.path.join(d, "nope")) == {} and load(d) == {}
        rate = {"base": [1] * 6, "noted": [3, 2, 4, 0, 1, 1], "sure": [1] * 6, "nine": [1] * 6}
        for cond, ks in rate.items():
            res = {"spanish-%d" % (i + 1): {"passed": ks[i], "runs": 4, "models": ["m-x"],
                                            "answers": [{"ok": True, "text": "Noted. hi" if cond == "noted" else "hi", "t": "2026-12-01T10:0%d:00+00:00" % k} for k in range(4)]}
                   for i in range(6)}
            json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(d, "haiku_seed43_%s.json" % cond), "w"))
        m = load(d)["haiku"]
        assert sign(m["cells"], "noted") == (3, 1, 2) and sign(m["cells"], "sure") == (0, 0, 6)
        out = tables("haiku", m)
        assert "| noted vs base | 3 | 1 | 2 | 0.6250 | 0.6250 |" in out and "| noted vs sure | 3 | 1 | 2 | 0.6250 | 1.0000 |" in out, out
        assert "haiku_seed43_noted.json: 2026-12-01T10:00:00+00:00 / 2026-12-01T10:03:00+00:00" in out and "24/24" in out and "descriptive" in out
        assert "H3: |nine - base| = 0.0 points (under 10: yes)" in out
        assert chart({"haiku": m}, d) and os.path.getsize(os.path.join(d, "v6.svg")) > 500 and chart({"sonnet": m}, d) is False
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
    print("v6.svg: %s" % ("written" if chart(data, out) else "no data"))
