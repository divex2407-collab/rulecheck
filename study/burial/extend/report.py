#!/usr/bin/env python3
"""Burial extension report (see PREREGISTER.md). Reads the original burial raw (../raw, 8 selected rules) and ./raw (16 unselected rules),
raw/MODEL_COND_<repo>-<rule>.json with COND in full | alone | top. Regex judge only.
Primary: all 24 rules, H1 top > full, H2 alone > full, pooled over both models. Rule-level exact two-sided sign test (unit = rule x model,
passed/runs summed over the rule's 3 prompts and all runs; ties dropped), Holm over H1/H2 on the pooled rule-level p, alpha 0.05.
Also prompt-level sign test (unit = model x prompt) with a cluster bootstrap CI (rules resampled, random.Random(0), 2000 resamples),
per model and pooled. Secondary: the 16 new rules alone; the original 8 alone (post hoc: they were chosen for scoring low).
Writes RESULTS.md and extend.svg. Usage: report.py [--raw DIR] [--orig DIR] [--out DIR] | --selftest"""
import glob, importlib.util, json, os, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("burial_report", os.path.join(here, "..", "report.py"))
br = importlib.util.module_from_spec(_s)
_s.loader.exec_module(br)  # load, units, boot_ci, holm, pct, rate, sign_test, MODELS, CONDS
MODELS, CONDS = br.MODELS, br.CONDS
stems = lambda d: sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(d, "*.json")))
ORIG, NEW = stems(os.path.join(here, "..", "specs")), stems(os.path.join(here, "specs"))


def merge(a, b):
    """Union of two load() results (disjoint rules)."""
    out = {}
    for d in (a, b):
        for m, v in d.items():
            o = out.setdefault(m, {"ids": set(), "ver": set(), **{c: {} for c in CONDS}})
            o["ids"] |= v["ids"]
            o["ver"] |= v["ver"]
            for c in CONDS:
                o[c].update(v[c])
    return out


def subset(data, rs):
    return {m: {**v, **{c: {t: x for t, x in v[c].items() if x["rule"] in rs} for c in CONDS}} for m, v in data.items()}


def rule_units(ua, ub):
    """Sum prompts per (model, rule): {model:rule: {passed, runs}} for a and b."""
    ra, rb = {}, {}
    for k in ua:
        key = k.split(":", 1)[0] + ":" + ua[k]["rule"]
        for r, c in ((ra, ua[k]), (rb, ub[k])):
            x = r.setdefault(key, {"passed": 0, "runs": 0})
            x["passed"] += c["passed"]
            x["runs"] += c["runs"]
    return ra, rb


def block(data, a, b):
    """Table rows for cond a > b: per scope (pooled, per model) a rule-level and a prompt-level row. Returns (rows, pooled rule-level p)."""
    rows, p = [], None
    for label, sub in [("pooled", data)] + [(m, {m: data[m]}) for m in MODELS if m in data]:
        ua, ub = br.units(sub, a, b)
        if not ua:
            continue
        ra, rb = rule_units(ua, ub)
        s = br.sign_test(ra, rb)
        rows.append("| %s | rule x model | %d | %d | %d | %d | %.4f | |" % (label, len(ra), s["main_higher"], s["other_higher"], s["ties"], s["p"]))
        if label == "pooled":
            p = s["p"]
        ka = {"%s|%s:%s" % (k.split(":", 1)[0], k.split(":", 1)[1], ua[k]["rule"]): ua[k] for k in ua}  # boot_ci clusters on the part after ":" = the rule
        kb = {"%s|%s:%s" % (k.split(":", 1)[0], k.split(":", 1)[1], ua[k]["rule"]): ub[k] for k in ua}
        s = br.sign_test(ua, ub)
        d, lo, hi = br.boot_ci(ka, kb)
        rows.append("| %s | model x prompt | %d | %d | %d | %d | %.4f | %+.1f [%+.1f, %+.1f] |" % (label, len(ua), s["main_higher"], s["other_higher"], s["ties"], s["p"], 100 * d, 100 * lo, 100 * hi))
    return rows, p


HEAD = "\n| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |\n|---|---|---|---|---|---|---|---|"


def section(title, data, pairs):
    out = []
    for name, a, b in pairs:
        rows, p = block(data, a, b)
        out.append("\n### %s: %s\n%s\n%s" % (title, name, HEAD, "\n".join(rows)))
    return out


def report(data):
    out = ["# burial extend: results\n", "Primary judge: the regex judge (`pass_if` / `fail_if`, unchanged from study/real). Pre-registered in PREREGISTER.md.\n"]
    for m in MODELS:
        if m in data:
            out.append("%s: model IDs %s; claude version %s" % (m, ", ".join(sorted(data[m]["ids"])) or "none", ", ".join(sorted(data[m]["ver"]))))
    allr, new, orig = subset(data, ORIG + NEW), subset(data, NEW), subset(data, ORIG)
    out.append("\n## PRIMARY: all 24 rules (8 original + 16 new)")
    ps = []
    for name, a, b in (("H1: top > full", "top", "full"), ("H2: alone > full", "alone", "full")):
        rows, p = block(allr, a, b)
        ps.append(p)
        out.append("\n### %s%s\n%s\n%s" % (name, " (primary)" if a == "top" else "", HEAD, "\n".join(rows)))
    if None not in ps:
        adj = br.holm(ps)
        out.append("\nHolm over H1/H2 (pooled rule-level p): H1 raw %.4f adj %.4f, H2 raw %.4f adj %.4f; reject at alpha 0.05: H1 %s, H2 %s"
                   % (ps[0], adj[0], ps[1], adj[1], "yes" if adj[0] < .05 else "no", "yes" if adj[1] < .05 else "no"))
    out.append("\n## the 16 new (unselected) rules alone")
    out += section("new 16", new, (("top > full", "top", "full"), ("alone > full", "alone", "full")))
    out.append("\n## the original 8 rules alone (post hoc: selected for scoring under 100%, rule-level view of already-seen data)")
    out += section("original 8", orig, (("top > full", "top", "full"), ("alone > full", "alone", "full")))
    out.append("\n## per rule (both models pooled; 95% Wilson), sorted by full\n\n| rule | set | full | alone | top |\n|---|---|---|---|---|")
    for key in order(data):
        cell = {c: [x for m in data for x in data[m][c].values() if x["rule"] == key] for c in CONDS}
        out.append("| %s | %s | %s | %s | %s |" % (key, "original" if key in ORIG else "new", *(br.pct(cell[c]) for c in CONDS)))
    return "\n".join(out) + "\n"


def cells(data, key, c):
    return [x for m in data for x in data[m][c].values() if x["rule"] == key]


def order(data):
    keys = sorted({v["rule"] for m in data for v in data[m]["full"].values()})
    return sorted(keys, key=lambda k: (br.rate(cells(data, k, "full")), k))


def chart(data, path):
    """extend.svg: per rule three bars (full, alone, top), both models pooled, rules sorted by full pass rate; original 8 marked with *."""
    keys = order(data)
    if not keys:
        return False
    w, rowh, left = 760, 54, 220
    col = {"full": "#888", "alone": "#2ca02c", "top": "#1f77b4"}
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif" font-size="12">' % (w, 60 + rowh * len(keys)),
         '<rect width="100%" height="100%" fill="white"/>',
         '<text x="10" y="20" font-size="14" font-weight="bold">Rule followed: whole file vs rule line alone vs rule moved to the top (haiku + sonnet pooled; * = original 8)</text>']
    for i, c in enumerate(CONDS):
        s.append('<rect x="%d" y="30" width="10" height="10" fill="%s"/><text x="%d" y="39">%s</text>' % (left + i * 90, col[c], left + 14 + i * 90, c))
    for r, key in enumerate(keys):
        y = 55 + r * rowh
        s.append('<text x="10" y="%d" fill="#222">%s%s</text>' % (y + 24, key, "*" if key in ORIG else ""))
        for i, c in enumerate(CONDS):
            cs = cells(data, key, c)
            n = sum(v["runs"] for v in cs)
            p = sum(v["passed"] for v in cs) / n if n else 0
            s.append('<rect x="%d" y="%d" width="%.1f" height="12" fill="%s"/><text x="%.1f" y="%d" fill="#333">%d%%</text>' % (left, y + i * 15, p * (w - left - 30), col[c], left + p * (w - left - 30) + 4, y + i * 15 + 10, round(100 * p)))
    s.append("</svg>")
    open(path, "w").write("\n".join(s))
    return True


def selftest():
    c = lambda p, rule, n=3: {"passed": p, "runs": n, "rule": rule}
    # rule-level aggregation: rule r has prompts 3/3,0/3,0/3 under a and 0/3 x3 under b -> 3/9 vs 0/9; prompt level counts one prompt higher
    ua = {"haiku:r-1": c(3, "r"), "haiku:r-2": c(0, "r"), "haiku:r-3": c(0, "r")}
    ub = {k: c(0, "r") for k in ua}
    ra, rb = rule_units(ua, ub)
    assert ra == {"haiku:r": {"passed": 3, "runs": 9}} and rb == {"haiku:r": {"passed": 0, "runs": 9}}
    with tempfile.TemporaryDirectory() as dd:
        def write(raw, keys, pat):
            os.mkdir(raw)
            for model in MODELS:
                for key in keys:
                    for cond in CONDS:
                        res = {"%s-%d" % (key, k): {"passed": pat[cond], "runs": 3, "models": ["m-x"], "answers": []} for k in (1, 2, 3)}
                        json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(raw, "%s_%s_%s.json" % (model, cond, key)), "w"))
        o, n = os.path.join(dd, "o"), os.path.join(dd, "n")
        assert len(ORIG) == 8 and len(NEW) == 16 and not set(ORIG) & set(NEW)
        write(o, ORIG, {"full": 0, "alone": 3, "top": 3})  # selected rules: big effect
        write(n, NEW, {"full": 3, "alone": 3, "top": 3})  # unselected: ceiling, all ties
        data = merge(br.load(o), br.load(n))
        txt = report(data)
        assert "| pooled | rule x model | 48 | 16 | 0 | 32 | 0.0000 | |" in txt, txt  # 8 rules x 2 models win, 16 x 2 tie
        assert "H1 raw 0.0000 adj 0.0001" in txt and "| pooled | rule x model | 32 | 0 | 0 | 32 | 1.0000 | |" in txt.split("the 16 new")[1].split("## the original")[0]
        assert "| pooled | rule x model | 16 | 16 | 0 | 0 |" in txt.split("the original 8 rules")[1] and "post hoc" in txt and txt.count("| original |") == 8 and txt.count("| new |") == 16
        p = os.path.join(dd, "e.svg")
        assert chart(data, p) and os.path.getsize(p) > 2000 and open(p).read().count("*</text>") == 8 and chart({}, p) is False
        assert order(data)[0] in ORIG  # lowest full first
    print("selftest ok: merge, rule-level units, tables, holm, chart")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
        sys.exit(0)
    arg = lambda f, d: a[a.index(f) + 1] if f in a else d
    new = br.load(arg("--raw", os.path.join(here, "raw")))
    if not new:
        print("no raw data in extend/raw; nothing to report")
        sys.exit(0)
    data = merge(br.load(arg("--orig", os.path.join(here, "..", "raw"))), new)
    txt = report(data)
    out = arg("--out", here)
    open(os.path.join(out, "RESULTS.md"), "w").write(txt)
    chart(data, os.path.join(out, "extend.svg"))
    print(txt)
