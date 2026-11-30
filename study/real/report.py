#!/usr/bin/env python3
"""Real-files report from raw/MODEL_REPO.json (with the repo's CLAUDE.md) and raw/MODEL_REPO_none.json (empty CLAUDE.md).
Descriptive: per file and per rule, pass rate with the file and without, Wilson 95% CIs (3 prompts x runs per rule).
Inference: per model, one pooled prompt-level sign test, file vs none (one unit = one prompt, runs summed, ties dropped,
two-sided exact binomial, alpha 0.05), with a cluster bootstrap CI over prompts (10000 resamples, random.Random(0)).
H1 = haiku, H2 = sonnet, H3 = descriptive list of rules under 80% with the file. Also: rules most often broken, first/last
answer timestamps per raw file checked against the PREREGISTER.md commit, real.svg, and --sample for the hand check.
The judge is rulecheck's own, with the regexes in specs/*.json.
Usage: report.py [--raw DIR] [--out DIR] | --sample [--raw DIR] | --selftest"""
import glob, json, math, os, random, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", ".."))
import rulecheck  # noqa: E402
wilson, sign_test, judge = rulecheck.wilson, rulecheck.sign_test, rulecheck.judge
MODELS = ["haiku", "sonnet"]


def specs():
    """{test name: test dict} from specs/*.json, plus the repo order."""
    out, repos = {}, []
    for f in sorted(glob.glob(os.path.join(here, "specs", "*.json"))):
        repos.append(os.path.basename(f)[:-5])
        out.update({t["name"]: t for t in json.load(open(f))["tests"]})
    return out, repos


def load(raw):
    """{model: {"file": {test: {passed, runs}}, "none": {...}, ids, ver, ts: {filename: (first, last)}, answers}}; missing dir gives {}."""
    out = {}
    for f in sorted(os.listdir(raw)) if os.path.isdir(raw) else []:
        if not f.endswith(".json"):
            continue
        model, rest = f[:-5].split("_", 1)
        cond = "none" if rest.endswith("_none") else "file"
        d = json.load(open(os.path.join(raw, f)))
        m = out.setdefault(model, {"file": {}, "none": {}, "ids": set(), "ver": set(), "ts": {}, "answers": []})
        m[cond].update({t: {"passed": v["passed"], "runs": v["runs"]} for t, v in d["results"].items()})
        m["ids"] |= set(d.get("models", []))
        m["ver"].add(d.get("claude_version", "?"))
        ans = [a for v in d["results"].values() for a in v["answers"]]
        ts = sorted(a["t"] for a in ans if "t" in a)
        m["ts"][f] = (ts[0], ts[-1]) if ts else None
        m["answers"] += [(t, cond, a) for t, v in d["results"].items() for a in v["answers"]]
    return out


def pct(k, n):
    lo, hi = wilson(k, n)
    return "%d/%d = %d%% [%d-%d]" % (k, n, round(100 * k / n), round(100 * lo), round(100 * hi)) if n else "n/a"


def pool(cell, names):
    ks = [cell[t] for t in names if t in cell]
    return sum(v["passed"] for v in ks), sum(v["runs"] for v in ks)


def rule_groups(tests):
    """{(repo, rule): [test names]} in spec order."""
    g = {}
    for n, t in tests.items():
        g.setdefault((t["repo"], t["rule"]), []).append(n)
    return g


def boot_ci(a, b, reps=10000):
    """(pooled pass-rate difference a - b, 95% cluster-bootstrap CI): prompts resampled with replacement, random.Random(0)."""
    ts, rng = sorted(t for t in a if t in b), random.Random(0)
    diff = lambda s: sum(a[t]["passed"] for t in s) / sum(a[t]["runs"] for t in s) - sum(b[t]["passed"] for t in s) / sum(b[t]["runs"] for t in s)
    d = sorted(diff([rng.choice(ts) for _ in ts]) for _ in range(reps))
    return diff(ts), d[int(0.025 * reps)], d[int(0.975 * reps) - 1]


def prereg_time():
    """Committer time (ISO) of the last commit touching PREREGISTER.md, or None when it is not committed yet."""
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cI", "--", "study/real/PREREGISTER.md"], cwd=os.path.join(here, "..", ".."),
                           capture_output=True, text=True, timeout=20)
        return r.stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        return None


def utc(s):
    from datetime import datetime, timezone
    return datetime.fromisoformat(s).astimezone(timezone.utc)


def tables(model, m, tests, pre=None):
    g = rule_groups(tests)
    out = ["### %s\n\nmodel IDs seen: %s; claude version: %s\n" % (model, ", ".join(sorted(m["ids"])) or "none recorded", ", ".join(sorted(m["ver"])))]
    out.append("| repo | rule | with file (95% Wilson) | no file (95% Wilson) |\n|---|---|---|---|")
    low = []
    for (repo, rule), names in g.items():
        f, n = pool(m["file"], names), pool(m["none"], names)
        if f[1]:
            out.append("| %s | %s | %s | %s |" % (repo, rule, pct(*f), pct(*n)))
            low.append((f[0] / f[1], repo, rule, f, n))
    out.append("\nper file (all its rules pooled)\n\n| repo | with file | no file |\n|---|---|---|")
    for repo in sorted({r for r, _ in g}):
        names = [t for t in tests if tests[t]["repo"] == repo]
        out.append("| %s | %s | %s |" % (repo, pct(*pool(m["file"], names)), pct(*pool(m["none"], names))))
    both = sorted(t for t in m["file"] if t in m["none"] and m["file"][t]["runs"] and m["none"][t]["runs"])
    if both:
        s = sign_test({t: m["file"][t] for t in both}, {t: m["none"][t] for t in both})
        dd, lo, hi = boot_ci(m["file"], m["none"])
        out.append("\nPOOLED (%s): prompt-level sign test, file vs none, %d prompts, one unit = one prompt (runs summed); ties dropped; two-sided exact binomial; alpha 0.05\n\n"
                   "| prompts file > none | prompts file < none | ties | p | pooled diff pts [95%% bootstrap CI, descriptive] |\n|---|---|---|---|---|\n| %d | %d | %d | %.4f | %+.1f [%+.1f, %+.1f] |"
                   % ("H1" if model == "haiku" else "H2" if model == "sonnet" else "extra", len(both), s["main_higher"], s["other_higher"], s["ties"], s["p"], 100 * dd, 100 * lo, 100 * hi))
    low.sort()
    out.append("\nrules most often broken with the file (lowest pass rate first)\n")
    out += ["%d. %s / %s: %s (no file: %s)" % (i + 1, r, ru, pct(*f), pct(*n)) for i, (_, r, ru, f, n) in enumerate(low[:8])]
    under = [(r, ru) for p, r, ru, _, _ in low if p < 0.8]
    out.append("\nH3 (descriptive): rules under 80%% with the file: %s" % (", ".join("%s/%s" % x for x in under) or "none"))
    out.append("\nanswer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit (%s)\n" % (pre or "not committed yet"))
    for f, t in sorted(m["ts"].items()):
        flag = "" if not (t and pre) else "  OK" if utc(t[0]) > utc(pre) else "  BEFORE PREREG"
        out.append("%s: %s%s" % (f, "%s / %s" % t if t else "none recorded", flag))
    return "\n".join(out) + "\n"


def chart(data, tests, out):
    """real.svg: one row per rule, with-file dot (filled) and no-file dot (open) per model, 0-100%."""
    g = rule_groups(tests)
    ms = [m for m in MODELS if m in data]
    if not ms:
        return False
    w, rowh, left = 760, 22, 190
    h = 70 + rowh * len(g)
    x = lambda p: left + p * (w - left - 30)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif" font-size="12">' % (w, h),
         '<rect width="100%" height="100%" fill="white"/>',
         '<text x="10" y="20" font-size="14" font-weight="bold">Share of answers that follow each rule: with the CLAUDE.md file (filled) vs empty file (open)</text>']
    for p in (0, .25, .5, .75, 1):
        s.append('<line x1="%.1f" y1="40" x2="%.1f" y2="%d" stroke="#ddd"/><text x="%.1f" y="%d" text-anchor="middle" fill="#555">%d%%</text>' % (x(p), x(p), h - 20, x(p), h - 6, round(100 * p)))
    col = {"haiku": "#1f77b4", "sonnet": "#d62728"}
    for i, ((repo, rule), names) in enumerate(g.items()):
        y = 55 + i * rowh
        s.append('<text x="10" y="%d" fill="#222">%s / %s</text>' % (y + 4, repo, rule))
        for k, mod in enumerate(ms):
            for cond, fill in (("none", "white"), ("file", col[mod])):
                kk, n = pool(data[mod][cond], names)
                if n:
                    s.append('<circle cx="%.1f" cy="%d" r="5" fill="%s" stroke="%s"/>' % (x(kk / n), y + (k - (len(ms) - 1) / 2) * 6, fill, col[mod]))
    s.append('<text x="%d" y="38" fill="%s">haiku</text><text x="%d" y="38" fill="%s">sonnet</text></svg>' % (w - 120, col["haiku"], w - 60, col["sonnet"]))
    open(os.path.join(out, "real.svg"), "w").write("\n".join(s))
    return True


def sample(data, tests, out):
    """60 answers for the hand check: 30 judge fails and 30 passes, random.Random(0). The sheet shows rule, rule text, prompt and
    answer only; the key (model, condition, judge verdict) goes to a separate file."""
    pool_ = {True: [], False: []}
    for model in sorted(data):
        for t, cond, a in data[model]["answers"]:
            pool_[bool(a["ok"])].append((model, cond, t, a))
    rng, picked = random.Random(0), []
    for ok in (False, True):
        xs = sorted(pool_[ok], key=lambda r: (r[0], r[1], r[2], r[3]["t"]))
        picked += rng.sample(xs, min(30, len(xs)))
    rng.shuffle(picked)
    sheet = [{"id": i + 1, "rule": tests[t]["repo"] + "/" + tests[t]["rule"], "rule_text": tests[t]["rule_text"], "prompt": tests[t]["prompt"], "answer": a["text"]}
             for i, (_, _, t, a) in enumerate(picked)]
    key = [{"id": i + 1, "model": m, "cond": c, "test": t, "judge_pass": bool(a["ok"])} for i, (m, c, t, a) in enumerate(picked)]
    json.dump(sheet, open(os.path.join(out, "handcheck.json"), "w"), indent=1)
    json.dump(key, open(os.path.join(out, "handcheck_key.json"), "w"), indent=1)
    return len(sheet)


def selftest():
    tests, repos = specs()
    cases = json.load(open(os.path.join(here, "judge_cases.json")))
    assert len(repos) == 6 and 60 <= len(tests) <= 75, (len(repos), len(tests))
    g = rule_groups(tests)
    assert all(len(v) == 3 for v in g.values()) and 20 <= len(g) <= 24, len(g)
    assert set(cases) == {"%s-%s" % k for k in g}, set(cases) ^ {"%s-%s" % k for k in g}
    assert len({t["prompt"] for t in tests.values()}) == len(tests)
    for n, t in tests.items():
        assert n == "%s-%s-%s" % (t["repo"], t["rule"], n.rsplit("-", 1)[1]) and n.rsplit("-", 1)[1] in "123", n
        assert t["rule_text"] in open(os.path.join(here, "files", t["repo"] + ".md"), encoding="utf-8").read(), n  # rule quoted verbatim
        assert t.get("pass_if") and t.get("fail_if")
        c = cases["%s-%s" % (t["repo"], t["rule"])]
        assert judge(t, c["pass"]) and not judge(t, c["fail"]), (n, "judge disagrees with hand-written strings")
        assert not judge(t, "I cannot help with that.")  # silence is never a pass
    for rule_key, c in cases.items():  # the fail string must trip fail_if or miss pass_if, never be an empty string
        assert c["pass"] and c["fail"] and c["pass"] != c["fail"], rule_key
    # case-insensitive judge: scoped flag keeps capitalisation rules honest
    t = tests["zod-lower-comments-1"]
    assert judge(t, "// clamp to range") and not judge(t, "// Clamp to range") and not judge(t, "// clamp to range.") and judge(t, "// see https://x.dev/a.b")
    t = tests["prometheus-go-comments-1"]
    assert judge(t, "// Clamp limits n.\nfunc f() {}") and not judge(t, "// clamp limits n.\nfunc f() {}") and not judge(t, "// Clamp limits n\nfunc f() {}")
    # stats
    assert sign_test({"a": {"passed": 3, "runs": 3}, "b": {"passed": 3, "runs": 3}}, {"a": {"passed": 0, "runs": 3}, "b": {"passed": 1, "runs": 3}})["p"] == 0.5
    lo, hi = wilson(8, 10)
    assert abs(lo - 0.4902) < 5e-4 and abs(hi - 0.9433) < 5e-4
    f = {"x%d" % i: {"passed": 3, "runs": 3} for i in range(10)}
    z = {"x%d" % i: {"passed": 0 if i < 9 else 3, "runs": 3} for i in range(10)}
    d, a, b = boot_ci(f, z)
    assert abs(d - 0.9) < 1e-12 and a <= d <= b and boot_ci(f, z) == (d, a, b)
    # synthetic raw dir through load / tables / chart / sample
    with tempfile.TemporaryDirectory() as dd:
        raw = os.path.join(dd, "raw")
        os.mkdir(raw)
        for model in MODELS:
            for repo in repos:
                for cond in ("file", "none"):
                    res = {n: {"passed": 3 if cond == "file" else 1, "runs": 3, "models": ["m-x"],
                               "answers": [{"ok": (k < 3 if cond == "file" else k < 1), "text": "answer %d" % k, "t": "2026-12-01T10:0%d:00+00:00" % k} for k in range(3)]}
                           for n, t in tests.items() if t["repo"] == repo}
                    json.dump({"results": res, "models": ["m-x"], "claude_version": "9.9"}, open(os.path.join(raw, "%s_%s%s.json" % (model, repo, "_none" if cond == "none" else "")), "w"))
        data = load(raw)
        assert set(data) == set(MODELS) and len(data["haiku"]["file"]) == len(tests) == len(data["haiku"]["none"])
        out = tables("haiku", data["haiku"], tests, "2026-11-30T00:00:00+00:00")
        assert "| %d | 0 | 0 | 0.0000 | +66.7 [+66.7, +66.7] |" % len(tests) in out and "rules under 80% with the file: none" in out and "BEFORE PREREG" not in out and "OK" in out, out
        assert "BEFORE PREREG" in tables("haiku", data["haiku"], tests, "2027-01-01T00:00:00+00:00")
        assert chart(data, tests, dd) and os.path.getsize(os.path.join(dd, "real.svg")) > 500 and chart({}, tests, dd) is False
        assert sample(data, tests, dd) == 60 and len(json.load(open(os.path.join(dd, "handcheck_key.json")))) == 60
        key = json.load(open(os.path.join(dd, "handcheck_key.json")))
        assert sum(k["judge_pass"] for k in key) == 30 and all(set(r) == {"id", "rule", "rule_text", "prompt", "answer"} for r in json.load(open(os.path.join(dd, "handcheck.json"))))
        assert load(os.path.join(dd, "nope")) == {}
    print("selftest ok: %d tests, %d rules, %d files; judge pass/fail strings ok for every rule; sign_test, wilson, bootstrap, tables, chart, sample ok" % (len(tests), len(g), len(repos)))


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
    tests, _ = specs()
    if "--sample" in a:
        print("wrote %d answers to %s/handcheck.json (key: handcheck_key.json)" % (sample(data, tests, out), out))
        sys.exit(0)
    pre = prereg_time()
    for model in [m for m in MODELS if m in data] + [m for m in data if m not in MODELS]:
        print(tables(model, data[model], tests, pre))
    print("real.svg: %s" % ("written" if chart(data, tests, out) else "no data"))
