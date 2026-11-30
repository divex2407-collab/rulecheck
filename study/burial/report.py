#!/usr/bin/env python3
"""Burial report from raw/MODEL_COND_<repo>-<rule>.json, COND in full | alone | top. Primary judge: the regex judge (pass_if / fail_if).
A claude-judge re-score of the saved answers is secondary and not part of the pre-registered tests.
H1 (primary): alone > full. H2: top > full. Unit = (model, prompt), runs summed; exact two-sided sign test, ties dropped, pooled over both
models; Holm over H1/H2 (alpha 0.05). Also per model, a cluster bootstrap CI (prompts resampled, both models carried along,
random.Random(0), 2000 resamples) for the pooled pass-rate difference, a per-rule table, and H3 (exploratory): Spearman rho between
file line count and the per-rule (alone - full) difference. Writes RESULTS.md and burial.svg.
Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import json, math, os, random, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", ".."))
import rulecheck  # noqa: E402
sign_test, wilson = rulecheck.sign_test, rulecheck.wilson
MODELS, CONDS = ["haiku", "sonnet"], ["full", "alone", "top"]


def load(raw):
    """{model: {cond: {test: {passed, runs}}}, "_rules": {test: key}, "_ver": ...}; missing dir gives {}."""
    out = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if not f.endswith(".json"):
            continue
        model, cond, key = f[:-5].split("_", 2)
        d = json.load(open(os.path.join(raw, f)))
        m = out.setdefault(model, {"ids": set(), "ver": set(), **{c: {} for c in CONDS}})
        for t, v in d["results"].items():
            m[cond][t] = {"passed": v["passed"], "runs": v["runs"], "rule": key}
        m["ids"] |= set(d.get("models", []))
        m["ver"].add(d.get("claude_version", "?"))
    return out


def units(data, a, b):
    """{(model:test): cell} for cond a and b, only where both have runs."""
    ua, ub = {}, {}
    for mod in data:
        for t in data[mod][a]:
            if t in data[mod][b] and data[mod][a][t]["runs"] and data[mod][b][t]["runs"]:
                ua[mod + ":" + t], ub[mod + ":" + t] = data[mod][a][t], data[mod][b][t]
    return ua, ub


def rate(cells):
    n = sum(c["runs"] for c in cells)
    return sum(c["passed"] for c in cells) / n if n else float("nan")


def boot_ci(ua, ub, reps=2000):
    """(difference of pooled pass rates a - b, 95% CI): prompts (not model-prompts) resampled with replacement, random.Random(0)."""
    prompts = sorted({k.split(":", 1)[1] for k in ua})
    by = {p: [k for k in ua if k.split(":", 1)[1] == p] for p in prompts}
    rng = random.Random(0)

    def diff(ps):
        ks = [k for p in ps for k in by[p]]
        return rate([ua[k] for k in ks]) - rate([ub[k] for k in ks])
    d = sorted(diff([rng.choice(prompts) for _ in prompts]) for _ in range(reps))
    return diff(prompts), d[int(0.025 * reps)], d[int(0.975 * reps) - 1]


def holm(ps):
    """Holm-adjusted p-values, same order."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def spearman(x, y):
    def ranks(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
                j += 1
            for k in range(i, j + 1):
                r[s[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy) if sx and sy else float("nan")


def pct(cells):
    k, n = sum(c["passed"] for c in cells), sum(c["runs"] for c in cells)
    if not n:
        return "n/a"
    lo, hi = wilson(k, n)
    return "%d/%d = %d%% [%d-%d]" % (k, n, round(100 * k / n), round(100 * lo), round(100 * hi))


def compare(data, a, b):
    """Sign test + bootstrap row for cond a vs b pooled, and per model. Returns (rows, pooled p)."""
    rows, p = [], None
    for label, sub in [("pooled", data)] + [(m, {m: data[m]}) for m in MODELS if m in data]:
        ua, ub = units(sub, a, b)
        if not ua:
            continue
        s = sign_test(ua, ub)
        d, lo, hi = boot_ci(ua, ub)
        rows.append("| %s | %d | %d | %d | %d | %.4f | %+.1f [%+.1f, %+.1f] |" % (label, len(ua), s["main_higher"], s["other_higher"], s["ties"], s["p"], 100 * d, 100 * lo, 100 * hi))
        if label == "pooled":
            p = s["p"]
    return rows, p


def line_counts():
    out = {}
    d = os.path.join(here, "..", "real", "files")
    for f in os.listdir(d):
        if f.endswith(".md") and f != "NOTICE.md":
            out[f[:-3]] = open(os.path.join(d, f), encoding="utf-8").read().count("\n") + 1
    return out


def rules(data):
    """{rule key: [test names]} from the data."""
    g = {}
    for mod in data:
        for t, v in data[mod]["full"].items():
            g.setdefault(v["rule"], set()).add(t)
    return {k: sorted(v) for k, v in sorted(g.items())}


def report(data):
    out = ["# burial: results\n", "Primary judge: the regex judge (`pass_if` / `fail_if`, unchanged from study/real). A claude-judge re-score of the saved answers is secondary and exploratory.\n"]
    for m in MODELS:
        if m in data:
            out.append("%s: model IDs %s; claude version %s" % (m, ", ".join(sorted(data[m]["ids"])) or "none", ", ".join(sorted(data[m]["ver"]))))
    head = ("\n| scope | units (model x prompt) | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95%% cluster bootstrap CI] |\n|---|---|---|---|---|---|---|")
    ps = []
    for h, (a, b, name) in enumerate([("alone", "full", "H1 (primary): alone > full"), ("top", "full", "H2: top > full")]):
        rows, p = compare(data, a, b)
        ps.append(p)
        out.append("\n## %s\n%s\n%s" % (name, head, "\n".join(rows)))
    if None not in ps:
        adj = holm(ps)
        out.append("\nHolm over H1/H2 (pooled p): H1 raw %.4f adj %.4f, H2 raw %.4f adj %.4f; reject at alpha 0.05: H1 %s, H2 %s"
                   % (ps[0], adj[0], ps[1], adj[1], "yes" if adj[0] < .05 else "no", "yes" if adj[1] < .05 else "no"))
    lc, g = line_counts(), rules(data)
    out.append("\n## per rule (both models pooled; 95% Wilson)\n\n| rule | file lines | full | alone | top |\n|---|---|---|---|---|")
    xs, ys = [], []
    for key, names in g.items():
        cell = {c: [data[m][c][t] for m in data for t in names if t in data[m][c]] for c in CONDS}
        repo = next((r for r in lc if key.startswith(r + "-")), key)
        out.append("| %s | %s | %s | %s | %s |" % (key, lc.get(repo, "?"), pct(cell["full"]), pct(cell["alone"]), pct(cell["top"])))
        if cell["full"] and cell["alone"] and repo in lc:
            xs.append(lc[repo]), ys.append(rate(cell["alone"]) - rate(cell["full"]))
    if len(xs) > 2:
        out.append("\nH3 (exploratory): Spearman rho between file line count and (alone - full) per rule = %.2f over %d rules (rules in the same file share a line count; no test)" % (spearman(xs, ys), len(xs)))
    return "\n".join(out) + "\n"


def chart(data, path):
    """burial.svg: per rule three bars (full, alone, top), both models pooled, 0-100%."""
    g = rules(data)
    if not g:
        return False
    w, rowh, left = 760, 54, 200
    h = 60 + rowh * len(g)
    x = lambda p: left + p * (w - left - 30)
    col = {"full": "#888", "alone": "#2ca02c", "top": "#1f77b4"}
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif" font-size="12">' % (w, h),
         '<rect width="100%" height="100%" fill="white"/>',
         '<text x="10" y="20" font-size="14" font-weight="bold">Rule followed: whole file vs rule line alone vs rule moved to the top (haiku + sonnet pooled)</text>']
    for i, c in enumerate(CONDS):
        s.append('<rect x="%d" y="30" width="10" height="10" fill="%s"/><text x="%d" y="39">%s</text>' % (left + i * 90, col[c], left + 14 + i * 90, c))
    for r, (key, names) in enumerate(g.items()):
        y = 55 + r * rowh
        s.append('<text x="10" y="%d" fill="#222">%s</text>' % (y + 24, key))
        for i, c in enumerate(CONDS):
            cells = [data[m][c][t] for m in data for t in names if t in data[m][c]]
            n = sum(v["runs"] for v in cells)
            p = sum(v["passed"] for v in cells) / n if n else 0
            s.append('<rect x="%d" y="%d" width="%.1f" height="12" fill="%s"/><text x="%.1f" y="%d" fill="#333">%d%%</text>' % (left, y + i * 15, p * (w - left - 30), col[c], x(p) + 4, y + i * 15 + 10, round(100 * p)))
    s.append("</svg>")
    open(path, "w").write("\n".join(s))
    return True


def selftest():
    # stats
    assert holm([0.01, 0.04]) == [0.02, 0.04] and holm([0.04, 0.01]) == [0.04, 0.02] and holm([0.03, 0.04]) == [0.06, 0.06]
    assert abs(spearman([1, 2, 3, 4], [1, 2, 3, 4]) - 1) < 1e-12 and abs(spearman([1, 2, 3, 4], [4, 3, 2, 1]) + 1) < 1e-12 and abs(spearman([1, 1, 2, 3], [1, 2, 3, 4]) - 0.9487) < 1e-3
    c = lambda p, n=3: {"passed": p, "runs": n}
    ua = {"haiku:t%d" % i: c(3) for i in range(10)}
    ub = {"haiku:t%d" % i: c(0 if i < 9 else 3) for i in range(10)}
    d, lo, hi = boot_ci(ua, ub)
    assert abs(d - 0.9) < 1e-12 and lo <= d <= hi and boot_ci(ua, ub) == (d, lo, hi)
    s = sign_test(ua, ub)
    assert (s["main_higher"], s["other_higher"], s["ties"], s["p"]) == (9, 0, 1, round(2 / 2 ** 9, 6))
    # synthetic raw dir: alone always passes, top passes half, full never
    with tempfile.TemporaryDirectory() as dd:
        raw = os.path.join(dd, "raw")
        os.mkdir(raw)
        for model in MODELS:
            for key in ("zod-no-log", "deno-no-force", "prisma-no-npx"):
                for cond, p in (("full", 0), ("alone", 3), ("top", 1)):
                    res = {"%s-%d" % (key, k): {"passed": p, "runs": 3, "models": ["m-x"], "answers": []} for k in (1, 2, 3)}
                    json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(raw, "%s_%s_%s.json" % (model, cond, key)), "w"))
        data = load(raw)
        assert set(data) == set(MODELS) and len(data["haiku"]["alone"]) == 9
        txt = report(data)
        assert "| pooled | 18 | 18 | 0 | 0 | 0.0000 | +100.0 [+100.0, +100.0] |" in txt and "H1 raw 0.0000 adj 0.0000" in txt and "| pooled | 18 | 18 | 0 | 0 |" in txt.split("## H2")[1], txt
        assert "regex judge" in txt and "zod-no-log | 184" in txt
        assert chart(data, os.path.join(dd, "b.svg")) and os.path.getsize(os.path.join(dd, "b.svg")) > 500 and chart({}, os.path.join(dd, "c.svg")) is False
        assert load(os.path.join(dd, "nope")) == {}
    print("selftest ok: holm, spearman, sign test, bootstrap, report, chart")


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
    txt = report(data)
    open(os.path.join(out, "RESULTS.md"), "w").write(txt)
    chart(data, os.path.join(out, "burial.svg"))
    print(txt)
