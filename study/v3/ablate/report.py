#!/usr/bin/env python3
"""Ablation report: haiku abl0/ablNoted/ablCaptain/ablExclaim pooled british+spanish passes with Wilson 95% CIs, one-sided
Fisher tests (H1, Holm over 2), the H2 gap, the cross-model B vs C table (H3), the hand-check false-fail rate and ablate.svg.
abl0 = mix/raw/haiku_mixB.json. Usage: report.py [--raw DIR] [--mixraw DIR] [--out DIR] [--handcheck FILE] [--list-fails] | --selftest"""
import importlib.util, json, math, os, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_report", os.path.join(here, "..", "mix", "report.py"))
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)
wilson, bars, pooled, pct, load = mr.wilson, mr.bars, mr.pooled, mr.pct, mr.load

HAIKU = ["abl0", "ablNoted", "ablCaptain", "ablExclaim"]
RULES = ["british-spelling", "spanish"]


def fisher_greater(a, b, c, d):
    """One-sided exact p that row 1 [a, b] has this many or more successes than row 2 [c, d] (hypergeometric upper tail)."""
    r1, c1, n = a + b, a + c, a + b + c + d
    return min(1.0, sum(math.comb(r1, x) * math.comb(n - r1, c1 - x) for x in range(a, min(r1, c1) + 1)) / math.comb(n, c1))


def holm(ps):
    """Holm-adjusted p-values, same order as ps."""
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return adj


def gather(raw, mixraw):
    """cells[model][block]: ablate/raw plus haiku mixB/mixC from mix/raw (abl0 = that mixB)."""
    cells = load(raw)
    ref = load(mixraw).get("haiku", {})
    h = cells.setdefault("haiku", {})
    for b in ("mixB", "mixC"):
        if b in ref:
            h.setdefault(b, ref[b])
    if "mixB" in h:
        h["abl0"] = h["mixB"]
    return {m: b for m, b in cells.items() if b}


def tables(cells):
    out, h = [], cells.get("haiku", {})
    bl = [b for b in HAIKU if b in h and pooled(h[b])[1]]
    if bl:
        out.append("### haiku ablation (abl0 = mix/raw/haiku_mixB.json)\n\nmodel IDs seen: %s; claude version: %s\n" % (
            ", ".join(sorted({i for b in bl for i in h[b]["ids"]})) or "none recorded", ", ".join(sorted({h[b]["ver"] for b in bl})))
            + "\n| block | british+spanish passes/n (95% Wilson) | british | spanish |\n|---|---|---|---|")
        out += ["| %s | %s | %s |" % (b, pct(*pooled(h[b])), " | ".join("%d/%d" % h[b]["rules"][r] if r in h[b]["rules"] else "-" for r in RULES)) for b in bl]
        if "abl0" in bl:
            k0, n0 = pooled(h["abl0"])
            ts = [b for b in ("ablNoted", "ablCaptain") if b in bl]
            ps = [fisher_greater(*(lambda k, n: (k, n - k, k0, n0 - k0))(*pooled(h[b]))) for b in ts]
            out.append("\nH1, one-sided Fisher (block > abl0), Holm over 2 tests (alpha 0.05):\n\n| test | p | Holm p | reject |\n|---|---|---|---|")
            out += ["| %s > abl0 | %.4f | %.4f | %s |" % (b, p, q, "yes" if q <= .05 else "no") for b, p, q in zip(ts, ps, holm(ps))]
            if len(ts) < 2:
                out.append("(only %d of 2 tests have data; Holm over the planned 2 would be stricter)" % len(ts))
            if "ablExclaim" in bl:
                kx, nx = pooled(h["ablExclaim"])
                g = 100 * (kx / nx - k0 / n0)
                out.append("\nH2 (descriptive): ablExclaim - abl0 = %+.1f points; not more than 10 above: %s" % (g, "yes" if g <= 10 else "no"))
        out.append("")
    gaps = {}
    rows = []
    for m, blocks in cells.items():
        if all(b in blocks and pooled(blocks[b])[1] for b in ("mixB", "mixC")):
            (kb, nb), (kc, nc) = pooled(blocks["mixB"]), pooled(blocks["mixC"])
            gaps[m] = 100 * (kc / nc - kb / nb)
            rows.append("| %s | %s | %s | %+.1f |" % (m, pct(kb, nb), pct(kc, nc), gaps[m]))
    if rows:
        out += ["### cross-model: mixB vs mixC (n=20 per rule)\n", "| model | mixB | mixC | gap (C - B, points) |\n|---|---|---|---|"] + rows
        if "haiku" in gaps and len(gaps) > 1:
            out.append("\nH3 (descriptive): gap smaller than haiku's (%+.1f): %s" % (gaps["haiku"], ", ".join(
                "%s %s" % (m, "yes" if abs(g) < abs(gaps["haiku"]) else "no") for m, g in gaps.items() if m != "haiku")))
        out.append("")
    return "\n".join(out)


def handcheck(raw, mixraw, labels_path=None):
    """Failing british/spanish answers of haiku mixB and mixC, listed for hand labelling, and the false-fail rate once
    labels exist. labels file: {"mixB/british-spelling": ["true"|"regex", ...]} in the order listed (the raw `fails` order)."""
    items = {}
    for b in ("mixB", "mixC"):
        for d in (raw, mixraw):
            f = os.path.join(d, "haiku_%s.json" % b)
            if os.path.exists(f):
                for r in RULES:
                    items["%s/%s" % (b, r)] = json.load(open(f))["results"].get(r, {}).get("fails", [])
                break
    labels = json.load(open(labels_path)) if labels_path and os.path.exists(labels_path) else {}
    out, lab, bad = [], 0, 0
    for k, fl in items.items():
        ls = labels.get(k, [])
        lab += len(ls)
        bad += sum(1 for x in ls if x == "regex")
        out.append("%s: %d failing answers, %d labelled" % (k, len(fl), len(ls)))
    tot = sum(len(v) for v in items.values())
    out.append("hand check: %d failing answers in total; %d labelled; regex false fails %d%s" % (
        tot, lab, bad, " = %d%% of labelled" % round(100 * bad / lab) if lab else " (no labels yet)"))
    return "\n".join(out), items


def chart(cells, out):
    h = cells.get("haiku", {})
    return bars(os.path.join(out, "ablate.svg"), "british+spanish pass rate: mixB plus one rule (haiku)",
                [("haiku", {"haiku": {b: pooled(h[b]) for b in HAIKU if b in h}})], HAIKU, ["haiku"])


def selftest():
    assert abs(fisher_greater(8, 2, 1, 5) - 280 / 11440) < 1e-12  # hand count: (45*6 + 10) / C(16,9)
    assert abs(fisher_greater(3, 1, 1, 3) - 17 / 70) < 1e-12 and fisher_greater(0, 5, 5, 0) == 1.0
    assert abs(fisher_greater(5, 0, 0, 5) - 1 / math.comb(10, 5)) < 1e-12
    assert all(abs(x - y) < 1e-12 for x, y in zip(holm([0.01, 0.04]), [0.02, 0.04])) and holm([0.03, 0.04]) == [0.06, 0.06]
    assert holm([0.04, 0.01]) == [0.04, 0.02] and holm([0.9]) == [0.9]
    with tempfile.TemporaryDirectory() as d:
        raw, mraw = os.path.join(d, "raw"), os.path.join(d, "mraw")
        assert gather(raw, mraw) == {} and tables({}) == ""
        os.makedirs(raw), os.makedirs(mraw)

        def put(dirn, model, block, ks, fl=("The capital is X.",)):
            res = {r: {"passed": k, "runs": 20, "fails": list(fl)[:1], "models": ["m-" + model]} for r, k in zip(RULES, ks)}
            json.dump({"results": res, "models": ["m-" + model], "claude_version": "9.9"}, open(os.path.join(dirn, "%s_%s.json" % (model, block)), "w"))
        put(mraw, "haiku", "mixB", (3, 4)), put(mraw, "haiku", "mixC", (10, 9))
        put(raw, "haiku", "ablNoted", (15, 12)), put(raw, "haiku", "ablCaptain", (4, 4)), put(raw, "haiku", "ablExclaim", (4, 5))
        put(raw, "sonnet", "mixB", (18, 17)), put(raw, "sonnet", "mixC", (19, 19))
        cells = gather(raw, mraw)
        assert pooled(cells["haiku"]["abl0"]) == (7, 40)
        t = tables(cells)
        assert "ablNoted > abl0 | 0.00" in t and "ablCaptain > abl0 | 0.5" in t and "| no |" in t and "| yes |" in t, t
        assert "H2 (descriptive): ablExclaim - abl0 = +5.0 points; not more than 10 above: yes" in t, t
        assert "| sonnet |" in t and "gap smaller than haiku's (+30.0): sonnet yes" in t, t
        assert chart(cells, d) and os.path.getsize(os.path.join(d, "ablate.svg")) > 500
        assert chart({"sonnet": cells["sonnet"]}, d) is False
        lab = os.path.join(d, "labels.json")
        json.dump({"mixB/spanish": ["regex"], "mixC/spanish": ["true"]}, open(lab, "w"))
        assert "regex false fails 1 = 50% of labelled" in handcheck(raw, mraw, lab)[0]
        assert "no labels yet" in handcheck(raw, mraw)[0]
    print("selftest ok: fisher_greater(8,2,1,5)=%.4f holm([.01,.04])=%s" % (fisher_greater(8, 2, 1, 5), holm([.01, .04])))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
        sys.exit(0)
    arg = lambda f, d: a[a.index(f) + 1] if f in a else d
    raw, mixraw, out = arg("--raw", os.path.join(here, "raw")), arg("--mixraw", os.path.join(here, "..", "mix", "raw")), arg("--out", here)
    if "--list-fails" in a:
        text, items = handcheck(raw, mixraw)
        print(text)
        for k, fl in items.items():
            for i, x in enumerate(fl):
                print("%s #%d: %s" % (k, i, x.replace("\n", " ")[:300]))
        sys.exit(0)
    cells = gather(raw, mixraw)
    if not cells:
        print("no raw data in %s or %s; nothing to report" % (raw, mixraw))
        sys.exit(0)
    print(tables(cells))
    print(handcheck(raw, mixraw, arg("--handcheck", os.path.join(here, "handcheck.json")))[0])
    print("ablate.svg: %s" % ("written" if chart(cells, out) else "no data"))
