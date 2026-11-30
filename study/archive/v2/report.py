#!/usr/bin/env python3
"""v2 report: markdown tables + length.svg / depth.svg / ruletype.svg from raw/MODEL_COND.json.
Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import json, math, os, sys

here = os.path.dirname(os.path.abspath(__file__))
LENGTH = ["L0", "mid150", "mid600", "mid1500", "top1500", "end1500"]
DEPTH = ["d0", "d30k", "d100k"]
CONTROLS = ["mid150", "mid150s2", "mid150off", "mid150scope", "d100k", "d100ks2"]
STYLE = {"british-spelling", "spanish"}  # rules about the whole reply; the other 6 are actions/artifacts
COLORS = {"haiku": "#0969da", "sonnet": "#bf8700", "opus": "#1a7f37"}


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load(raw):
    """{model: {cond: {rule: (passed, runs)}}}; d0 is read from MODEL_d0.json or, failing that, MODEL_L0.json."""
    cells = {}
    for f in sorted(os.listdir(raw)):
        if f.endswith(".json"):
            model, cond = f[:-5].split("_", 1)
            res = json.load(open(os.path.join(raw, f)))["results"]
            cells.setdefault(model, {})[cond] = {r: (v["passed"], v["runs"]) for r, v in res.items()}
    for conds in cells.values():
        if "L0" in conds and "d0" not in conds:
            conds["d0"] = conds["L0"]
    return cells


def pooled(cell):
    k, n = sum(v[0] for v in cell.values()), sum(v[1] for v in cell.values())
    lo, hi = wilson(k, n)
    return k, n, lo, hi


def fmt(cell):
    k, n, lo, hi = pooled(cell)
    return "%d%% [%d–%d] n=%d" % (round(100 * k / n), round(100 * lo), round(100 * hi), n)


def tables(cells):
    out = []
    for model, conds in cells.items():
        cs = [c for c in LENGTH + DEPTH[1:] if c in conds]
        out.append("### %s\n\n| condition | pooled pass rate (8 rules, 95%% Wilson) |\n|---|---|" % model)
        out += ["| %s | %s |" % (c, fmt(conds[c])) for c in cs]
        rules = list(conds[cs[0]])
        out.append("\n| rule | " + " | ".join(cs) + " |\n|---|" + "---|" * len(cs))
        for r in rules:
            out.append("| %s | " % r + " | ".join("%d/%d" % conds[c][r] if r in conds[c] else "-" for c in cs) + " |")
        out.append("")
    return "\n".join(out)


def split(cell):
    """(style, action) as (passed, n) pairs."""
    st = [v for r, v in cell.items() if r in STYLE]
    ac = [v for r, v in cell.items() if r not in STYLE]
    return [(sum(v[0] for v in g), sum(v[1] for v in g)) for g in (st, ac)]


def extra_tables(cells):
    h = cells.get("haiku")
    if not h:
        return ""
    row = lambda k, n: "%d/%d | %d%% | %d–%d%%" % ((k, n, round(100 * k / n)) + tuple(round(100 * x) for x in wilson(k, n))) if n else "- | - | -"
    out = ["### haiku controls\n", "| condition | pooled pass rate (8 rules, 95% Wilson) |", "|---|---|"]
    out += ["| %s | %s |" % (c, fmt(h[c]) if c in h else "not run") for c in CONTROLS]
    cc = [c for c in CONTROLS if c in h]
    out += ["", "| rule (passes/20) | " + " | ".join(cc) + " |", "|---|" + "---|" * len(cc)]
    out += ["| %s | " % r + " | ".join("%d/%d" % h[c][r] for c in cc) + " |" for r in h[cc[0]]]
    out += ["", "### haiku by rule type\n", "| condition | style rules (british-spelling, spanish) passes/n | % | 95% Wilson | action rules (other 6) passes/n | % | 95% Wilson |",
            "|---|---|---|---|---|---|---|"]
    for c in [c for c in dict.fromkeys(LENGTH + DEPTH[1:] + CONTROLS) if c in h]:
        out.append("| %s | " % c + " | ".join(row(*g) for g in split(h[c])) + " |")
    return "\n".join(out) + "\n"


def ruletype_chart(cells, xs, path):
    h = cells.get("haiku", {})
    xs = [x for x in xs if x in h]
    if not xs:
        return False
    W, H, L, R, T, B = 640, 380, 70, 610, 80, 300
    X = lambda i: L + (R - L) * (i + 0.5) / len(xs)
    Y = lambda v: B - (B - T) * v
    cols = (("style rules (2)", "#bf8700"), ("action rules (6)", "#0969da"))
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H),
         '<text x="320" y="32" text-anchor="middle" font-size="17" font-weight="bold" fill="#1f2328">Haiku: style rules fade; one added line restores them</text>']
    for v in (0, .25, .5, .75, 1):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#d0d7de"/>' % (L, Y(v), R, Y(v)))
        s.append('<text x="62" y="%.1f" text-anchor="end" font-size="12" fill="#57606a">%d</text>' % (Y(v) + 4, 100 * v))
    bw = 34
    for j, (name, col) in enumerate(cols):
        s.append('<rect x="%d" y="%d" width="10" height="10" fill="%s"/><text x="%d" y="%d" font-size="12" fill="#1f2328">%s</text>'
                 % (L + 130 * j, 46, col, L + 14 + 130 * j, 55, name))
    for i, x in enumerate(xs):
        s.append('<text x="%.1f" y="324" text-anchor="middle" font-size="14" fill="#1f2328">%s</text>' % (X(i), x))
        for j, (k, n) in enumerate(split(h[x])):
            if not n:
                continue
            lo, hi = wilson(k, n)
            cx = X(i) + (j - .5) * (bw + 4)
            col = cols[j][1]
            s.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" fill="%s" fill-opacity="0.35" stroke="%s"/>' % (cx - bw / 2, Y(k / n), bw, B - Y(k / n), col, col))
            s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f2328"/>' % (cx, Y(lo), cx, Y(hi)))
            for e in (lo, hi):
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f2328"/>' % (cx - 4, Y(e), cx + 4, Y(e)))
            s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="11" fill="#1f2328">%d%%</text>' % (cx, Y(hi) - 4, round(100 * k / n)))
    s.append('<text x="%d" y="348" text-anchor="middle" font-size="13" fill="#1f2328">condition (n = 40 style, 120 action per bar)</text>' % ((L + R) // 2))
    s.append('<text transform="translate(18,%d) rotate(-90)" text-anchor="middle" font-size="13" fill="#1f2328">rule followed (%%)</text>' % ((T + B) // 2))
    s.append('<text x="%d" y="368" text-anchor="middle" font-size="11" fill="#57606a">bars = pass rate, whiskers = 95%% Wilson interval</text>' % ((L + R) // 2))
    s.append("</svg>")
    open(path, "w").write("\n".join(s) + "\n")
    return True


def chart(cells, xs, title, xlabel, path):
    models = [m for m in ("haiku", "sonnet", "opus") if m in cells and any(c in cells[m] for c in xs)]
    if not models:
        return False
    W, H, L, R, T, B = 640, 380, 70, 610, 80, 300
    X = lambda i: L + (R - L) * (i + 0.5) / len(xs)
    Y = lambda v: B - (B - T) * v
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H),
         '<text x="320" y="32" text-anchor="middle" font-size="17" font-weight="bold" fill="#1f2328">%s</text>' % title]
    for v in (0, .25, .5, .75, 1):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#d0d7de"/>' % (L, Y(v), R, Y(v)))
        s.append('<text x="62" y="%.1f" text-anchor="end" font-size="12" fill="#57606a">%d</text>' % (Y(v) + 4, 100 * v))
    for i, x in enumerate(xs):
        s.append('<text x="%.1f" y="324" text-anchor="middle" font-size="14" fill="#1f2328">%s</text>' % (X(i), x))
    for j, m in enumerate(models):
        col, pts = COLORS[m], []
        off = (j - (len(models) - 1) / 2) * 10
        for i, x in enumerate(xs):
            if x in cells[m]:
                k, n, lo, hi = pooled(cells[m][x])
                cx = X(i) + off
                pts.append((cx, Y(k / n)))
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>' % (cx, Y(lo), cx, Y(hi), col))
                for e in (lo, hi):
                    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s"/>' % (cx - 4, Y(e), cx + 4, Y(e), col))
        if len(pts) > 1:
            s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2"/>' % (" ".join("%.1f,%.1f" % p for p in pts), col))
        for cx, cy in pts:
            s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (cx, cy, col))
        s.append('<rect x="%d" y="%d" width="10" height="10" fill="%s"/><text x="%d" y="%d" font-size="12" fill="#1f2328">%s</text>'
                 % (L + 90 * j, 46, col, L + 14 + 90 * j, 55, m))
    s.append('<text x="%d" y="348" text-anchor="middle" font-size="13" fill="#1f2328">%s</text>' % ((L + R) // 2, xlabel))
    s.append('<text transform="translate(18,%d) rotate(-90)" text-anchor="middle" font-size="13" fill="#1f2328">rule followed (%%)</text>' % ((T + B) // 2))
    s.append('<text x="%d" y="368" text-anchor="middle" font-size="11" fill="#57606a">pooled over 8 rules; dots = pass rate, whiskers = 95%% Wilson interval</text>' % ((L + R) // 2))
    s.append("</svg>")
    open(path, "w").write("\n".join(s) + "\n")
    return True


def selftest():
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.490) < .005 and abs(hi - 0.943) < .005, (lo, hi)
    assert wilson(0, 10)[0] == 0 and wilson(10, 10)[1] == 1
    assert split({"spanish": (1, 2), "pnpm": (3, 4), "british-spelling": (0, 2)}) == [(1, 4), (3, 4)]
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
        sys.exit("no raw files in " + raw)
    print(tables(cells))
    print(extra_tables(cells))
    for name, xs, t, xl in (("length", LENGTH, "Rule followed vs CLAUDE.md length and rule position",
                         "L0 = rules only; midN = rules after N lines of notes; top/end1500 = rules first/last in 1500 lines"),
                        ("depth", DEPTH, "Rule followed vs earlier conversation depth",
                         "tokens of unrelated conversation before the test prompt (d0 = none)")):
        print("%s.svg: %s" % (name, "written" if chart(cells, xs, t, xl, os.path.join(out, name + ".svg")) else "no data"))
    print("ruletype.svg: %s" % ("written" if ruletype_chart(cells, ["L0", "mid150", "mid150off", "mid150scope", "d100k"], os.path.join(out, "ruletype.svg")) else "no data"))
