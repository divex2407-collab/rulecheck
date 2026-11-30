#!/usr/bin/env python3
"""v4 report from raw/MODEL_seedS_COND.json: pooled pass rate per condition with Wilson 95% CIs; the PRIMARY-HONEST prompt-level
sign test (sum passes over seeds per prompt, ties dropped, two-sided exact binomial) with a cluster bootstrap CI over prompts;
the cell-level sign test (seeds are filler, not independent); H3 noise floor; a POST HOC contrast-aware re-judge; v4.svg.
Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import importlib.util, json, math, os, random, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_report", os.path.join(here, "..", "v3", "mix", "report.py"))
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)
wilson, bars, pct = mr.wilson, mr.bars, mr.pct
sys.path.insert(0, os.path.join(here, "..", "..", ".."))
import rulecheck  # noqa: E402
CONDS = ["base", "noted", "exclaim", "null"]
CUE = r"american|u\.s\.|us english|us spelling|\bor\s|\(|spelled"
TESTS = {t["name"]: t for t in json.load(open(os.path.join(here, "spec.json")))["tests"]}


def contrast_judge(test, text):
    """POST HOC judge: the US form is cut out when a contrast cue sits within 40 chars. shortcut: a cue-to-US-form span can also swallow a British form between them."""
    f = test.get("fail_if")
    if not f or not test.get("pass_if", "").startswith("colour"):  # british tests only
        return rulecheck.judge(test, text)
    us = f[f.index("(") + 1:f.rindex(")")]
    return rulecheck.judge({**test, "ignore": r"(?:%s).{0,40}\b(?:%s)\w*|\b(?:%s)\w*.{0,40}(?:%s)" % (CUE, us, us, CUE)}, text)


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
            c = out.setdefault(model, {"cells": {}, "post": {}, "ids": set(), "ver": set()})
            c["cells"].setdefault(cond, {}).update({(seed, t): (v["passed"], v["runs"]) for t, v in d["results"].items()})
            c["post"].setdefault(cond, {}).update({(seed, t): (v["passed"] + sum(contrast_judge(TESTS[t], x) for x in v.get("fails", [])), v["runs"]) for t, v in d["results"].items()})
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


def by_prompt(cells, cond):
    """{prompt: (passes, runs)} summed over seeds."""
    out = {}
    for (_, t), (k, n) in cells.get(cond, {}).items():
        a = out.get(t, (0, 0))
        out[t] = (a[0] + k, a[1] + n)
    return out


def prompt_sign(cells, cond, base="base"):
    """(wins, losses, ties) of cond vs base per prompt (passes summed over seeds); the prompt is the independent unit."""
    c, b = by_prompt(cells, cond), by_prompt(cells, base)
    r = [c[t][0] / c[t][1] - b[t][0] / b[t][1] for t in b if t in c and b[t][1] and c[t][1]]
    return sum(x > 1e-12 for x in r), sum(x < -1e-12 for x in r), sum(abs(x) <= 1e-12 for x in r)


def boot_ci(cells, cond, base="base", reps=10000):
    """(pooled pass-rate difference, 95% cluster-bootstrap CI): prompts resampled with replacement, random.Random(0)."""
    c, b = by_prompt(cells, cond), by_prompt(cells, base)
    ts, rng = sorted(t for t in b if t in c), random.Random(0)
    diff = lambda s: sum(c[t][0] for t in s) / sum(c[t][1] for t in s) - sum(b[t][0] for t in s) / sum(b[t][1] for t in s)
    d = sorted(diff([rng.choice(ts) for _ in ts]) for _ in range(reps))
    return diff(ts), d[int(0.025 * reps)], d[int(0.975 * reps) - 1]


def tables(model, m):
    cells = m["cells"]
    cs = [c for c in CONDS if c in cells and pooled(cells[c])[1]]
    out = ["### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model, ", ".join(sorted(m["ids"])) or "none recorded", ", ".join(sorted(m["ver"]))),
           "| condition | pooled passes/n (95% Wilson) | british | spanish |\n|---|---|---|---|"]
    for c in cs:
        out.append("| %s | %s | %s |" % (c, pct(*pooled(cells[c])), " | ".join(
            "%d/%d" % pooled(cells[c], lambda k, r=r: k[1].startswith(r)) for r in ("british", "spanish"))))
    if "base" in cs:
        out.append("\nPRIMARY-HONEST: prompt-level sign test vs base (passes summed over seeds per prompt; ties dropped; two-sided exact binomial) "
                   "and cluster bootstrap 95% CI over prompts of the pooled pass-rate difference (10000 resamples)\n\n"
                   "| cond | scope | prompts > base | prompts < base | ties | p | diff [95% CI] |\n|---|---|---|---|---|---|---|")
        for c in cs[1:]:
            for scope, keep in (("all", ""), ("british", "british"), ("spanish", "spanish")):
                sub = {k: {kk: v for kk, v in d.items() if kk[1].startswith(keep)} for k, d in cells.items()}
                w, l, t = prompt_sign(sub, c)
                ci = "%+.1f [%+.1f, %+.1f] pts" % tuple(100 * x for x in boot_ci(sub, c)) if keep == "" else "-"
                out.append("| %s | %s | %d | %d | %d | %.4f | %s |" % (c, scope, w, l, t, sign_test(w, l), ci))
        out.append("\nCELL LEVEL (seeds not independent, so p is too small): sign test vs base over cells (seed, prompt); ties dropped; two-sided exact binomial\n\n"
                   "| cond | scope | cells > base | cells < base | ties | p |\n|---|---|---|---|---|---|")
        for c in cs[1:]:
            for scope, keep in (("all 30", lambda k: True), ("british", lambda k: k[1].startswith("british")), ("spanish", lambda k: k[1].startswith("spanish"))):
                w, l, t = sign(cells, c, keep)
                out.append("| %s | %s | %d | %d | %d | %.4f |" % (c, scope, w, l, t, sign_test(w, l)))
        if "null" in cs:
            (kb, nb), (kn, nn) = pooled(cells["base"]), pooled(cells["null"])
            g = 100 * (kn / nn - kb / nb)
            out.append("\nH3: |null - base| = %.1f points; under 10: %s" % (abs(g), "yes" if abs(g) < 10 else "no"))
    post = m["post"]
    if "base" in post:
        out.append("\nPOST HOC (not pre-registered) contrast-aware re-judge of the stored failing answers: a British answer passes if it has the British form and the US form only near a contrast cue; prompt-level sign test vs base\n\n"
                   "| cond | pooled passes/n | prompts > base | prompts < base | ties | p |\n|---|---|---|---|---|---|")
        for c in cs:
            w, l, t = prompt_sign(post, c)
            out.append("| %s | %s | %s |" % (c, pct(*pooled(post[c])), "- | - | - | -" if c == "base" else "%d | %d | %d | %.4f" % (w, l, t, sign_test(w, l))))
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
        assert prompt_sign(m["cells"], "noted") == (3, 1, 2)  # one seed: prompt level equals cell level
        t = tables("haiku", m)
        assert "| noted | all | 3 | 1 | 2 | 0.6250 |" in t and "| noted | all 30 | 3 | 1 | 2 | 0.6250 |" in t and "POST HOC" in t and "H3: |null - base| = 0.0 points; under 10: yes" in t, t
        assert chart({"haiku": m}, d) and os.path.getsize(os.path.join(d, "v4.svg")) > 500
        assert chart({"sonnet": m}, d) is False
    # two seeds: cell level sees 3 wins and 1 loss, prompt level sums the seeds (a: 4 vs 4 tie, b: 0 vs 5 win)
    cells = {"base": {("7", "a"): (1, 4), ("11", "a"): (3, 4), ("7", "b"): (0, 4), ("11", "b"): (0, 4)},
             "x": {("7", "a"): (3, 4), ("11", "a"): (1, 4), ("7", "b"): (2, 4), ("11", "b"): (3, 4)}}
    assert sign(cells, "x") == (3, 1, 0) and prompt_sign(cells, "x") == (1, 0, 1)
    wins = {"base": {("7", t): (0, 4) for t in "abcdefghij"}, "x": {("7", t): (0 if t == "j" else 4, 4) for t in "abcdefghij"}}
    dd, lo, hi = boot_ci(wins, "x")
    assert abs(dd - 0.9) < 1e-12 and 0.7 <= lo <= 0.9 <= hi <= 1.0 and boot_ci(wins, "x") == (dd, lo, hi)
    assert sign_test(*prompt_sign(wins, "x")[:2]) == 2 / 512
    j = lambda t: contrast_judge(TESTS["british-2"], t)
    assert j("It is called a theatre (theater in US English).") and j("The theatre, spelled theater in the US.") and not j("It is called a theater.") and not j("The theatre and the neighbor.")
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
