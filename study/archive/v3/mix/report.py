#!/usr/bin/env python3
"""Mix report from raw/MODEL_BLOCK.json: british+spanish pooled passes per block with Wilson 95% CIs, the
pre-registered Fisher exact test of mixB vs mixC, a per-rule split and mix.svg.
Usage: report.py [--raw DIR] [--out DIR] | --selftest"""
import importlib.util, json, math, os, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("v3_report", os.path.join(here, "..", "report.py"))
v3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v3)
wilson, bars = v3.wilson, v3.bars  # same Wilson and bar-chart code as v3

BLOCKS = ["mixA", "mixB", "mixC", "mixD"]  # pre-registered order: A < B < C <= D
STYLE = {"mixA": "2 of 16", "mixB": "2 of 8", "mixC": "10 of 16", "mixD": "2 of 2"}


def fisher(a, b, c, d):
    """Two-sided exact p for [[a, b], [c, d]]: sum of table probabilities <= the observed one."""
    r1, c1, n = a + b, a + c, a + b + c + d
    pr = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p0 = pr(a)
    return min(1.0, sum(p for p in map(pr, range(max(0, c1 - (n - r1)), min(r1, c1) + 1)) if p <= p0 * (1 + 1e-9)))


def load(raw):
    """{model: {block: {rule: (k, n)}}} plus ids and versions; a missing dir or no files gives {}."""
    cells = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if f.endswith(".json"):
            model, block = f[:-5].split("_", 1)
            d = json.load(open(os.path.join(raw, f)))
            cells.setdefault(model, {})[block] = {"rules": {r: (v["passed"], v["runs"]) for r, v in d["results"].items()},
                                                  "ids": d.get("models", []), "ver": d.get("claude_version", "?")}
    return cells


def pooled(cell):
    return sum(k for k, _ in cell["rules"].values()), sum(n for _, n in cell["rules"].values())


def pct(k, n):
    lo, hi = wilson(k, n)
    return "%d/%d = %d%% [%d-%d]" % (k, n, round(100 * k / n), round(100 * lo), round(100 * hi))


def tables(cells):
    out = []
    for model, blocks in cells.items():
        bl = [b for b in BLOCKS if b in blocks and pooled(blocks[b])[1]]
        out.append("### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model,
                   ", ".join(sorted({i for b in bl for i in blocks[b]["ids"]})) or "none recorded",
                   ", ".join(sorted({blocks[b]["ver"] for b in bl})) or "?"))
        out.append("| block | style rules in block | british+spanish passes/n (95% Wilson) |\n|---|---|---|")
        out += ["| %s | %s | %s |" % (b, STYLE[b], pct(*pooled(blocks[b]))) for b in bl]
        if "mixB" in bl and "mixC" in bl:
            (kb, nb), (kc, nc) = pooled(blocks["mixB"]), pooled(blocks["mixC"])
            out.append("\nFisher exact, mixB vs mixC (two-sided): [[%d,%d],[%d,%d]] p = %.4f" % (kb, nb - kb, kc, nc - kc, fisher(kb, nb - kb, kc, nc - kc)))
        rates = [pooled(blocks[b])[0] / pooled(blocks[b])[1] for b in bl]
        out.append("rate order: " + " , ".join("%s %d%%" % (b, round(100 * r)) for b, r in zip(bl, rates)) + "; A < B < C <= D holds: %s"
                   % ("yes" if len(bl) == 4 and rates[0] < rates[1] < rates[2] <= rates[3] else "no or incomplete"))
        rules = sorted({r for b in bl for r in blocks[b]["rules"]})
        out.append("\n| rule | " + " | ".join(bl) + " |\n|---|" + "---|" * len(bl))
        out += ["| %s | " % r + " | ".join("%d/%d" % blocks[b]["rules"][r] if r in blocks[b]["rules"] else "-" for b in bl) + " |" for r in rules]
        out.append("")
    return "\n".join(out)


def chart(cells, out):
    panels = [(m, {m: {b: pooled(cells[m][b]) for b in BLOCKS if b in cells[m]}}) for m in cells]
    return bars(os.path.join(out, "mix.svg"), "british+spanish pass rate by rules block", panels, BLOCKS, ["haiku"]) \
        if "haiku" in cells else False


def selftest():
    assert abs(fisher(8, 2, 1, 5) - 0.0350) < .0005, fisher(8, 2, 1, 5)  # brute-forced separately: p = 0.034965
    assert abs(fisher(8, 2, 1, 5) - 0.034965) < 1e-5
    assert fisher(5, 5, 5, 5) == 1.0 and abs(fisher(10, 0, 0, 10) - 2 / math.comb(20, 10)) < 1e-12
    assert abs(fisher(3, 1, 1, 3) - 34 / 70) < 1e-12  # classic tea-tasting table
    assert abs(fisher(8, 2, 1, 5) - fisher(1, 5, 8, 2)) < 1e-12 and abs(fisher(8, 2, 1, 5) - fisher(2, 8, 5, 1)) < 1e-12
    with tempfile.TemporaryDirectory() as d:
        assert load(os.path.join(d, "nope")) == {} and load(d) == {}
        for b, k in (("mixA", 4), ("mixB", 5), ("mixC", 20), ("mixD", 36)):
            res = {"british-spelling": {"passed": k // 2, "runs": 20}, "spanish": {"passed": k - k // 2, "runs": 20}}
            json.dump({"results": res, "models": ["claude-haiku-x"], "claude_version": "9.9"}, open(os.path.join(d, "haiku_%s.json" % b), "w"))
        cells = load(d)
        t = tables(cells)
        assert "claude-haiku-x" in t and "A < B < C <= D holds: yes" in t and "mixB vs mixC (two-sided): [[5,35],[20,20]] p = " in t, t
        assert chart(cells, d) and os.path.getsize(os.path.join(d, "mix.svg")) > 500
        assert chart({"sonnet": cells["haiku"]}, d) is False
    print("selftest ok: fisher(8,2,1,5)=%.4f wilson(8,10)=%.3f..%.3f" % (fisher(8, 2, 1, 5), *wilson(8, 10)))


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
    print(tables(cells))
    print("mix.svg: %s" % ("written" if chart(cells, out) else "no data"))
