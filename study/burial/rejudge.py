#!/usr/bin/env python3
"""Re-score every burial answer (raw/ and extend/raw/) with the claude judge, then report on it.
Cache rejudge_claude.json: key "<raw dir>/<file>|<test>|<run index>" -> {claude_pass: True/False/None, claude_raw}. Resume-safe.
None (judge error / unparseable verdict) counts as a fail and is reported separately.
--report writes RESULTS-claude.md: the pre-registered rule-level tests of extend/report.py on claude verdicts (H1 top>full, H2 alone>full, Holm),
a POST HOC one-unit-per-rule test (two models' rates averaged), pooled diffs with cluster bootstrap by rule, regex-vs-claude agreement.
Usage: rejudge.py [--jobs 6] [--model sonnet] | --report | --selftest"""
import glob, importlib.util, json, os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", ".."))
import rulecheck  # noqa: E402
_s = importlib.util.spec_from_file_location("burial_extend_report", os.path.join(here, "extend", "report.py"))
er = importlib.util.module_from_spec(_s)
_s.loader.exec_module(er)
br, MODELS, CONDS, ORIG, NEW = er.br, er.MODELS, er.CONDS, er.ORIG, er.NEW
CACHE = os.path.join(here, "rejudge_claude.json")
DIRS = ("raw", os.path.join("extend", "raw"))  # spec dirs sit next to them: specs, extend/specs
clean = lambda s: re.sub(r"/(Users|home|private|tmp|var)/\S*|\S+@\S+", "<x>", s or "")[:100]


def items(root=here):
    """One dict per answer: key, rule_text, prompt, answer, model, cond, test, rule, regex."""
    out = []
    for rd in DIRS:
        specs = {}
        for f in glob.glob(os.path.join(root, os.path.dirname(rd), "specs", "*.json")):
            for t in json.load(open(f))["tests"]:
                specs[t["name"]] = t
        for f in sorted(glob.glob(os.path.join(root, rd, "*.json"))):
            model, cond, rule = os.path.basename(f)[:-5].split("_", 2)
            for test, v in json.load(open(f))["results"].items():
                for i, a in enumerate(v["answers"]):
                    out.append({"key": "%s/%s|%s|%d" % (rd.replace(os.sep, "/"), os.path.basename(f), test, i), "rule_text": specs[test]["rule_text"],
                                "prompt": specs[test]["prompt"], "answer": a["text"], "model": model, "cond": cond, "test": test, "rule": rule, "regex": bool(a["ok"])})
    return out


def rejudge(its, cache_path, judge, jobs=6):
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    save = lambda: json.dump(cache, open(cache_path, "w"), indent=1)
    todo = [x for x in its if x["key"] not in cache]
    with ThreadPoolExecutor(jobs) as ex:
        fs = {ex.submit(judge, x["rule_text"], x["prompt"], x["answer"]): x["key"] for x in todo}
        for n, f in enumerate(as_completed(fs), 1):
            v, raw = f.result()
            cache[fs[f]] = {"claude_pass": v, "claude_raw": clean(raw)}
            if n % 25 == 0:
                save()
    save()
    return cache


def build(its, cache):
    """br.load-shaped data from claude verdicts (None = fail). Also (agreement, none count)."""
    data = {m: {"ids": set(), "ver": set(), **{c: {} for c in CONDS}} for m in MODELS}
    agree = {c: [0, 0] for c in CONDS}
    nones = 0
    for x in its:
        v = cache[x["key"]]["claude_pass"]
        nones += v is None
        cell = data[x["model"]][x["cond"]].setdefault(x["test"], {"passed": 0, "runs": 0, "rule": x["rule"]})
        cell["runs"] += 1
        cell["passed"] += v is True
        agree[x["cond"]][0] += (v is True) == x["regex"]
        agree[x["cond"]][1] += 1
    for m in MODELS:
        data[m]["ids"].add("claude-judge")
    return data, agree, nones


def per_rule(data, a, b):
    """{rule: cell} per cond: the two models' pass rates averaged, one unit per rule (runs=1 so sign_test compares the means)."""
    ra, rb = {}, {}
    for r in sorted({v["rule"] for m in data for v in data[m][a].values()}):
        for out, c in ((ra, a), (rb, b)):
            rates = [br.rate([v for v in data[m][c].values() if v["rule"] == r]) for m in data]
            out[r] = {"passed": sum(rates) / len(rates), "runs": 1}
    return ra, rb


def report(its, cache):
    data, agree, nones = build(its, cache)
    sub = er.subset
    out = ["# burial: results re-scored with the claude judge\n",
           "Judge: `rulecheck.claude_judge` (sonnet) on every saved answer; None verdicts (judge error) count as fail: **%d None of %d answers**." % (nones, len(its)),
           "Tests (a) and (c) repeat extend/report.py's pre-registered rule-level sign tests on claude verdicts; (b) is POST HOC, added after seeing the regex results.\n"]
    sets = (("all 24 rules", ORIG + NEW), ("first 8 rules (selected for low scores, post hoc view)", ORIG), ("new 16 rules", NEW))
    for title, rs in sets:
        d = sub(data, rs)
        out.append("\n## %s" % title)
        ps = []
        for name, a, b in (("H1: top > full", "top", "full"), ("H2: alone > full", "alone", "full")):
            rows, p = er.block(d, a, b)
            ps.append(p)
            out.append("\n### (a)+(c) %s\n%s\n%s" % (name, er.HEAD, "\n".join(rows)))
        if None not in ps:
            adj = br.holm(ps)
            out.append("\nHolm over H1/H2 (pooled rule-level p): H1 raw %.4f adj %.4f, H2 raw %.4f adj %.4f" % (ps[0], adj[0], ps[1], adj[1]))
        out.append("\n### (b) POST HOC: one unit per rule (two models' rates averaged), exact two-sided sign test\n\n| contrast | rules | higher | lower | ties | p |\n|---|---|---|---|---|---|")
        for name, a, b in (("top > full", "top", "full"), ("alone > full", "alone", "full")):
            ra, rb = per_rule(d, a, b)
            s = rulecheck.sign_test(ra, rb)
            out.append("| %s | %d | %d | %d | %d | %.4f |" % (name, len(ra), s["main_higher"], s["other_higher"], s["ties"], s["p"]))
    out.append("\n## (d) regex vs claude agreement (answers where both give the same verdict)\n\n| condition | agree | of | % |\n|---|---|---|---|")
    for c in CONDS:
        k, n = agree[c]
        out.append("| %s | %d | %d | %d%% |" % (c, k, n, round(100 * k / n) if n else 0))
    out.append("\n## pass rate by condition (claude, both models)\n\n| set | full | alone | top |\n|---|---|---|---|")
    for title, rs in sets:
        d = sub(data, rs)
        out.append("| %s | %s |" % (title, " | ".join(br.pct([v for m in d for v in d[m][c].values()]) for c in CONDS)))
    return "\n".join(out) + "\n"


def selftest():
    mk = lambda m, c, r, t, i, rx: {"key": "raw/%s_%s_%s.json|%s|%d" % (m, c, r, t, i), "rule_text": "rt", "prompt": "p", "answer": "a", "model": m, "cond": c, "test": t, "rule": r, "regex": rx}
    its = [mk(m, c, r, r + "-1", i, c != "full") for m in MODELS for c in CONDS for r in ORIG[:2] for i in range(3)]
    verdict = lambda it: it["cond"] != "full" if it["rule"] == ORIG[0] else None  # r1 claude agrees with regex; r2 judge fails
    with tempfile.TemporaryDirectory() as d:
        cp, calls = os.path.join(d, "c.json"), []
        j = lambda rt, p, a: (calls.append(1), (True, "ok /home/x/y a@b.c"))[1]
        cache = rejudge(its[:30], cp, j, jobs=3)
        assert len(calls) == 30 and len(json.load(open(cp))) == 30 and "/home" not in open(cp).read() and "a@b.c" not in open(cp).read()
        rejudge(its[:30], cp, j)
        assert len(calls) == 30, "cached keys must be skipped"
        cache = {x["key"]: {"claude_pass": verdict(x), "claude_raw": ""} for x in its}
        data, agree, nones = build(its, cache)
        assert nones == 18 and agree["full"] == [12, 12] and agree["top"] == [6, 12]
        assert per_rule(sub := er.subset(data, ORIG[:2]), "top", "full")[0][ORIG[0]]["passed"] == 1 and per_rule(sub, "top", "full")[1][ORIG[0]]["passed"] == 0
        txt = report(its, cache)
        assert "18 None of 36" in txt and "POST HOC" in txt and "| top > full | 2 | 1 | 0 | 1 | 1.0000 |" in txt
    print("selftest ok: cache/resume, path scrub, None=fail, per-rule, report")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
        sys.exit(0)
    its = items()
    if "--report" in a:
        cache = json.load(open(CACHE))
        miss = [x["key"] for x in its if x["key"] not in cache]
        if miss:
            sys.exit("%d answers not yet judged; run without --report first" % len(miss))
        txt = report(its, cache)
        open(os.path.join(here, "RESULTS-claude.md"), "w").write(txt)
        print(txt)
        sys.exit(0)
    arg = lambda f, d: a[a.index(f) + 1] if f in a else d
    model = arg("--model", "sonnet")
    cache = rejudge(its, CACHE, lambda r, p, t: rulecheck.claude_judge(r, p, t, model=model), int(arg("--jobs", 6)))
    print("judged %d answers; None verdicts: %d" % (len(its), sum(cache[x["key"]]["claude_pass"] is None for x in its)))
