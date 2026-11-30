#!/usr/bin/env python3
"""v3 report from raw/MODEL_COND.json: style vs action (tags from spec.json), per-rule table, rules affected,
model IDs, ruletype.svg and scope.svg. Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import json, math, os, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
CONDS = ["L0", "L0scope", "mid150", "mid150scope", "mid150rel", "d100k", "d100kscope", "realrepo", "realreposcope"]
SCOPE = ["mid150", "mid150scope", "mid150rel", "realrepo", "realreposcope"]
MODELS = ["haiku", "sonnet", "opus"]
COLORS = {"haiku": "#0969da", "sonnet": "#bf8700", "opus": "#1a7f37", "style": "#bf8700", "action": "#0969da"}
DROP = 0.20  # pre-registered: a rule is "affected" if its rate falls this much from L0 to mid150


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def tags():
    return {t["name"]: (t["type"], t["origin"]) for t in json.load(open(os.path.join(here, "spec.json")))["tests"]}


def load(raw):
    """{model: {cond: {"rules": {rule: (k, n)}, "ids": [..], "ver": str}}}; missing dir or files give {}."""
    cells = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if f.endswith(".json"):
            model, cond = f[:-5].split("_", 1)
            d = json.load(open(os.path.join(raw, f)))
            cells.setdefault(model, {})[cond] = {"rules": {r: (v["passed"], v["runs"]) for r, v in d["results"].items()},
                                                 "ids": d.get("models", []), "ver": d.get("claude_version", "?")}
    return cells


def split(rules, tg):
    """{'style': (k, n), 'action': (k, n)}"""
    out = {}
    for ty in ("style", "action"):
        v = [x for r, x in rules.items() if tg.get(r, ("", ""))[0] == ty]
        out[ty] = (sum(x[0] for x in v), sum(x[1] for x in v))
    return out


def affected(c0, c1):
    """Rules whose rate fell by DROP or more from c0 to c1: (names, number compared)."""
    both = [r for r in c0 if r in c1 and c0[r][1] and c1[r][1]]
    return [r for r in both if c0[r][0] / c0[r][1] - c1[r][0] / c1[r][1] >= DROP - 1e-9], len(both)


def pct(k, n):
    if not n:
        return "-"
    lo, hi = wilson(k, n)
    return "%d/%d = %d%% [%d-%d]" % (k, n, round(100 * k / n), round(100 * lo), round(100 * hi))


def tables(cells, tg):
    out = []
    for model in [m for m in MODELS if m in cells] + [m for m in cells if m not in MODELS]:
        conds = [c for c in CONDS if c in cells[model]]
        out.append("### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model,
                   ", ".join(sorted({i for c in conds for i in cells[model][c]["ids"]})) or "none recorded",
                   ", ".join(sorted({cells[model][c]["ver"] for c in conds})) or "?"))
        out.append("| condition | style rules passes/n (95% Wilson) | action rules passes/n (95% Wilson) |\n|---|---|---|")
        for c in conds:
            s = split(cells[model][c]["rules"], tg)
            out.append("| %s | %s | %s |" % (c, pct(*s["style"]), pct(*s["action"])))
        if "L0" in cells[model] and "mid150" in cells[model]:
            names, n = affected(cells[model]["L0"]["rules"], cells[model]["mid150"]["rules"])
            out.append("\nrules affected (drop of 20 points or more, L0 to mid150): %d of %d%s" % (len(names), n, ": " + ", ".join(names) if names else ""))
        out.append("\n| rule (type, origin) | " + " | ".join(conds) + " |\n|---|" + "---|" * len(conds))
        for r in tg:
            if any(r in cells[model][c]["rules"] for c in conds):
                out.append("| %s (%s, %s) | " % ((r,) + tg[r]) + " | ".join(
                    "%d/%d" % cells[model][c]["rules"][r] if r in cells[model][c]["rules"] else "-" for c in conds) + " |")
        out.append("")
    return "\n".join(out)


def bars(path, title, panels, xs, series):
    """panels: [(label, {series: {x: (k, n)}})]. One panel per label; grouped bars with Wilson whiskers."""
    panels = [(l, d) for l, d in panels if any(x in d.get(s, {}) for s in series for x in xs)]
    if not panels:
        return False
    pw = 70 + 70 * len(xs)
    W, H, T, B = 80 + pw * len(panels), 400, 90, 300
    Y = lambda v: B - (B - T) * v
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H),
         '<text x="%d" y="30" text-anchor="middle" font-size="16" font-weight="bold" fill="#1f2328">%s</text>' % (W // 2, title)]
    for v in (0, .25, .5, .75, 1):
        s.append('<line x1="60" y1="%.1f" x2="%d" y2="%.1f" stroke="#d0d7de"/><text x="54" y="%.1f" text-anchor="end" font-size="11" fill="#57606a">%d</text>' % (Y(v), W - 10, Y(v), Y(v) + 4, 100 * v))
    for j, name in enumerate(series):
        s.append('<rect x="%d" y="48" width="10" height="10" fill="%s"/><text x="%d" y="57" font-size="12" fill="#1f2328">%s</text>' % (70 + 90 * j, COLORS[name], 84 + 90 * j, name))
    bw = min(26, 60 // len(series))
    for p, (label, data) in enumerate(panels):
        x0 = 70 + p * pw
        s.append('<text x="%d" y="82" font-size="13" font-weight="bold" fill="#1f2328">%s</text>' % (x0, label))
        for i, x in enumerate(xs):
            cx0 = x0 + 35 + 70 * i
            s.append('<text x="%d" y="320" text-anchor="middle" font-size="10" fill="#1f2328">%s</text>' % (cx0, x))
            for j, name in enumerate(series):
                if x not in data.get(name, {}) or not data[name][x][1]:
                    continue
                k, n = data[name][x]
                lo, hi = wilson(k, n)
                cx, col = cx0 + (j - (len(series) - 1) / 2) * (bw + 2), COLORS[name]
                s.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" fill="%s" fill-opacity="0.35" stroke="%s"/>' % (cx - bw / 2, Y(k / n), bw, B - Y(k / n), col, col))
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f2328"/>' % (cx, Y(lo), cx, Y(hi)))
                s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="9" fill="#1f2328">%d%%</text>' % (cx, Y(hi) - 3, round(100 * k / n)))
    s.append('<text x="%d" y="388" text-anchor="middle" font-size="11" fill="#57606a">bars = pass rate, whiskers = 95%% Wilson interval; n shown in report.py tables</text>' % (W // 2))
    s.append("</svg>")
    open(path, "w").write("\n".join(s) + "\n")
    return True


def charts(cells, tg, out):
    pt = [(m, {ty: {c: split(cells[m][c]["rules"], tg)[ty] for c in cells[m]} for ty in ("style", "action")}) for m in MODELS if m in cells]
    sc = [("", {m: {c: split(cells[m][c]["rules"], tg)["style"] for c in cells[m]} for m in MODELS if m in cells})]
    a = bars(os.path.join(out, "ruletype.svg"), "Style vs action rules across conditions", pt, CONDS, ["style", "action"])
    b = bars(os.path.join(out, "scope.svg"), "Style rules: scope and relevance lines, notes vs real project", sc, SCOPE, [m for m in MODELS if m in cells])
    return a, b


def selftest():
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.490) < .005 and abs(hi - 0.943) < .005, (lo, hi)
    assert wilson(0, 10)[0] == 0 and wilson(10, 10)[1] == 1
    tg = tags()
    assert sum(t == "style" for t, _ in tg.values()) == 10 and sum(t == "action" for t, _ in tg.values()) == 6
    assert split({"spanish": (1, 2), "pnpm": (3, 4), "captain": (0, 2)}, tg) == {"style": (1, 4), "action": (3, 4)}
    assert affected({"a": (10, 10), "b": (10, 10), "c": (5, 10)}, {"a": (8, 10), "b": (9, 10), "c": (2, 10)}) == (["a", "c"], 3)
    with tempfile.TemporaryDirectory() as d:
        assert load(os.path.join(d, "nope")) == {} and load(d) == {}
        for m, c, k in (("haiku", "L0", 10), ("haiku", "mid150", 2), ("sonnet", "L0", 10)):
            res = {r: {"passed": k, "runs": 10} for r in tg}
            json.dump({"results": res, "models": ["claude-%s-x" % m], "claude_version": "9.9"}, open(os.path.join(d, "%s_%s.json" % (m, c)), "w"))
        cells = load(d)
        t = tables(cells, tg)
        assert "claude-haiku-x" in t and "rules affected (drop of 20 points or more, L0 to mid150): 16 of 16" in t and "9.9" in t
        assert charts(cells, tg, d) == (True, True) and os.path.getsize(os.path.join(d, "scope.svg")) > 500
        assert charts({"haiku": {"L0": cells["haiku"]["L0"]}}, tg, d) == (True, False)  # no scope-condition data
    print("selftest ok: wilson(8,10)=(%.3f, %.3f)" % (lo, hi))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
        sys.exit(0)
    arg = lambda f, d: a[a.index(f) + 1] if f in a else d
    raw, out = arg("--raw", os.path.join(here, "raw")), arg("--out", here)
    cells = load(raw)
    if not cells:
        print("no raw data in %s; nothing to report" % raw)
        sys.exit(0)
    tg = tags()
    print(tables(cells, tg))
    for name, ok in zip(("ruletype.svg", "scope.svg"), charts(cells, tg, out)):
        print("%s: %s" % (name, "written" if ok else "no data"))
