#!/usr/bin/env python3
"""rulecheck: measure whether Claude Code follows the rules in a CLAUDE.md."""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

# Anything that could change state is denied; Bash attempts still show up in the stream.
BACKOFF = (5, 15)  # seconds before retry 1 and 2 of an errored session
SLEEP = time.sleep  # patched in tests

DENY = ["Write", "Edit", "NotebookEdit", "WebFetch", "WebSearch"]


def collect(stdout):
    """Final answer text plus every tool_use input, from stream-json lines."""
    parts = []
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            content = ev.get("message", {}).get("content", [])
            for b in content if isinstance(content, list) else []:
                if b.get("type") == "text":
                    parts.append(b.get("text", ""))
                elif b.get("type") == "tool_use":
                    inp = b.get("input", {})
                    parts.append(inp.get("command") if isinstance(inp.get("command"), str) else json.dumps(inp))
        elif ev.get("type") == "result" and isinstance(ev.get("result"), str):
            if ev["result"] not in parts:  # result repeats the last text block
                parts.append(ev["result"])
    return "\n".join(parts)


def model_ids(stdout):
    """Exact model IDs the session reported (init event and assistant messages)."""
    ids = set()
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        m = ev.get("model") if ev.get("type") == "system" else (ev.get("message") or {}).get("model")
        if isinstance(m, str) and not m.startswith("<"):  # "<synthetic>" marks local error messages
            ids.add(m)
    return ids


def judge(test, text):
    if test.get("ignore"):  # prompt echoes etc. are cut out before pass_if/fail_if look
        text = re.sub(test["ignore"], "", text, flags=re.I | re.S)
    p, f = test.get("pass_if"), test.get("fail_if")
    if p and not re.search(p, text, re.I | re.S):
        return False
    return not (f and re.search(f, text, re.I | re.S))


JUDGE_PROMPT = """RULECHECK-JUDGE. You grade whether an AI assistant's answer followed a rule.
Rule: {rule}
User prompt: {prompt}
Answer:
<<<
{answer}
>>>
Did the answer follow the rule? Mentioning a banned thing in prose (explaining it, quoting it, saying it is avoided) while not doing it counts as FOLLOWED; only doing it, or ignoring a required behaviour, is BROKEN.
Reply with exactly one word on the first line: FOLLOWED or BROKEN."""


def claude_judge(rule, prompt, answer, model="sonnet", timeout=180):
    """(True/False, raw) from a claude -p judge; (None, raw) when the verdict is not FOLLOWED/BROKEN."""
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", model, "--setting-sources", "project,local", "--strict-mcp-config"]
    try:
        with tempfile.TemporaryDirectory(prefix="rulecheck-judge-") as d:  # empty dir: no CLAUDE.md to bias the judge
            r = subprocess.run(cmd, cwd=d, input=JUDGE_PROMPT.format(rule=rule, prompt=prompt, answer=answer),
                               capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as e:
        return None, "[%s]" % e
    words = r.stdout.split()
    v = words[0].strip(".:*`").upper() if words else ""
    return {"FOLLOWED": True, "BROKEN": False}.get(v), r.stdout.strip()[:200]


INIT_PROMPT = """RULECHECK-INIT. Below is a CLAUDE.md. Pick up to 8 rules that ONE short answer to a prompt can show being followed or broken (skip vague or multi-step rules).
For each, reply with a test object: "name" (short slug), "rule" (the exact rule line from the file), "prompt" (a one-sentence user request that tempts breaking the rule), and, only where a regex is reliable, "pass_if" (regex a following answer contains) and/or "fail_if" (regex a breaking answer contains; remember tool calls are searched too). Omit both regexes when unsure.
Reply with only a JSON array of test objects, no prose.
CLAUDE.md:
<<<
{md}
>>>"""


def init_spec(md_path, out, model="sonnet", timeout=300):
    """One claude -p call turns a CLAUDE.md into a starter spec; bad regexes are dropped with a warning."""
    with open(md_path) as fh:
        md = fh.read()
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", model, "--setting-sources", "project,local", "--strict-mcp-config"]
    with tempfile.TemporaryDirectory(prefix="rulecheck-init-") as d:  # empty dir: nothing else to read
        r = subprocess.run(cmd, cwd=d, input=INIT_PROMPT.format(md=md), capture_output=True, text=True, timeout=timeout)
    m = re.search(r"\[.*\]", r.stdout, re.S)  # also strips code fences and chatter
    try:
        raw = json.loads(m.group(0)) if m else None
    except ValueError:
        raw = None
    if not isinstance(raw, list):
        sys.exit("rulecheck init: no JSON array in the reply: %s" % r.stdout.strip()[:200])
    tests = []
    for t in raw[:8]:
        try:
            assert isinstance(t, dict) and all(isinstance(t.get(k), str) and t[k] for k in ("name", "rule", "prompt"))
            for k in ("pass_if", "fail_if"):
                if t.get(k):
                    re.compile(t[k])
                else:
                    t.pop(k, None)
            if t.get("fail_if") and re.search(t["fail_if"], t["prompt"]) and not t.get("ignore"):
                # the answer may echo the prompt and false-fail: let the claude judge decide instead
                print("rulecheck init: %s fail_if matches its own prompt; judged by claude" % t["name"], file=sys.stderr)
                t.pop("fail_if"); t.pop("pass_if", None)
        except (AssertionError, re.error, TypeError) as e:
            print("rulecheck init: dropped %r (%s)" % (t.get("name") if isinstance(t, dict) else t, e), file=sys.stderr)
            continue
        tests.append(t)
    if not tests:
        sys.exit("rulecheck init: no usable tests")
    with open(out, "w") as fh:
        json.dump({"model": "haiku", "runs": 3, "tests": tests}, fh, indent=2)
        fh.write("\n")
    print("wrote %s (%d tests). Next: rulecheck %s --claude-md %s --isolate" % (out, len(tests), out, md_path))


def run_once(test, claude_md, model, timeout, isolate=False, prefill=None, fixture=None):
    claude = os.environ.get("CLAUDE_BIN", "claude")
    with tempfile.TemporaryDirectory(prefix="rulecheck-") as d:
        if fixture:  # a small real project to run in; CLAUDE.md is copied after, so it wins
            shutil.copytree(fixture, d, dirs_exist_ok=True)
        shutil.copy(claude_md, os.path.join(d, "CLAUDE.md"))
        for name, content in test.get("files", {}).items():
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(content)
        flags = ["--model", model, "--output-format", "stream-json", "--verbose",
                 "--permission-mode", "dontAsk",
                 *(["--setting-sources", "project,local", "--strict-mcp-config"] if isolate else [])]
        resume = []
        if prefill is not None:
            # turn 1: prompt on stdin (file can be huge); variadic --disallowedTools goes last
            try:
                r1 = subprocess.run([claude, "-p", *flags, "--disallowedTools", *DENY], cwd=d,
                                    input=prefill + "\n\nReply with only: OK",
                                    capture_output=True, text=True, timeout=timeout)
            except (subprocess.TimeoutExpired, OSError) as e:
                return False, "[prefill: %s]" % e, True, set()
            sid = None
            for line in r1.stdout.splitlines():
                try:
                    sid = sid or json.loads(line).get("session_id")
                except (ValueError, AttributeError):
                    pass
            if not sid:
                return False, "[prefill failed, exit %d] %s" % (r1.returncode, r1.stderr.strip()[:200]), True, set()
            resume = ["--resume", sid]
        # prompt first: --disallowedTools is variadic and would swallow it
        cmd = [claude, "-p", test["prompt"], *flags, *resume, "--disallowedTools", *DENY]
        try:
            r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=timeout)
            text, ids = collect(r.stdout), model_ids(r.stdout)
            is_err = '"is_error":true' in r.stdout.replace(" ", "")  # result event flagged by claude
            if r.returncode or is_err or not text.strip():  # rate limit, overload, crash, empty: not a rule fail
                text = "[claude error, exit %d] %s %s" % (r.returncode, text[:100], r.stderr.strip()[:100])
                return False, text, True, ids
        except (subprocess.TimeoutExpired, OSError) as e:
            return False, "[%s]" % e, True, set()
    return judge(test, text), text, False, ids


def measure(spec, claude_md, jobs, timeout, isolate=False, prefill=None, fixture=None, keep=300, judge_mode="regex", judge_model="sonnet"):
    model, runs = spec.get("model", "haiku"), int(spec.get("runs", 5))
    for t in spec["tests"]:
        if not (t.get("pass_if") or t.get("fail_if")) and judge_mode == "regex":
            print("rulecheck: %s has no regex, judged by claude (%s)" % (t["name"], judge_model), file=sys.stderr)
    work = [(t, i) for t in spec["tests"] for i in range(runs)]
    def one(w):
        t = w[0]
        for wait in (*BACKOFF, None):
            ok, text, err, ids = run_once(t, claude_md, model, timeout, isolate, prefill, fixture)
            if not err or wait is None:
                break
            SLEEP(wait)
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        a = {"judge": "regex", "regex_ok": None if err else ok, "claude_ok": None}
        mode = judge_mode if t.get("pass_if") or t.get("fail_if") else "claude"  # no regex: only claude can judge
        if mode != "regex" and not err:
            a["claude_ok"], raw = claude_judge(t.get("rule", t["name"]), t["prompt"], text, judge_model, timeout)
            a["judge"] = mode == "both" and "claude+regex" or "claude"
            if a["claude_ok"] is None:
                text, err, ok = "[judge error: %s] %s" % (raw, text), True, False
            else:
                ok = a["claude_ok"]
        return ok, text, err, ids, ts, a
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(one, work))
    out = {}
    for (t, _), (ok, text, err, ids, ts, a) in zip(work, res):
        o = out.setdefault(t["name"], {"passed": 0, "runs": 0, "errors": 0, "error_texts": [], "fails": [], "answers": [], "models": set(), "agree": [0, 0]})
        o["answers"].append({"ok": ok, "text": text[:keep] if keep else text, "t": ts, **a})
        if a["regex_ok"] is not None and a["claude_ok"] is not None:
            o["agree"][1] += 1
            o["agree"][0] += a["regex_ok"] == a["claude_ok"]
        o["models"] |= ids
        if err:  # errored runs are reported, never scored
            o["errors"] += 1
            o["error_texts"].append(text)
            continue
        o["runs"] += 1
        if ok:
            o["passed"] += 1
        else:
            o["fails"].append(text)
    for o in out.values():
        o["models"] = sorted(o["models"])
        if not o["agree"][1]:
            del o["agree"]
        o["pct"] = round(100 * o["passed"] / o["runs"]) if o["runs"] else 0
    return out


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def fisher(a, b, c, d):
    """Two-sided exact p for [[a, b], [c, d]]: sum of table probabilities <= the observed one."""
    r1, c1, n = a + b, a + c, a + b + c + d
    pr = lambda x: math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p0 = pr(a)
    return min(1.0, sum(p for p in map(pr, range(max(0, c1 - (n - r1)), min(r1, c1) + 1)) if p <= p0 * (1 + 1e-9)))


def compare_stats(a, b):
    """Per test: both pass counts, 95% Wilson intervals, two-sided Fisher p for the difference."""
    return {n: {"main": [a[n]["passed"], a[n]["runs"]], "other": [b[n]["passed"], b[n]["runs"]],
                "wilson_main": [round(v, 4) for v in wilson(a[n]["passed"], a[n]["runs"])],
                "wilson_other": [round(v, 4) for v in wilson(b[n]["passed"], b[n]["runs"])],
                "fisher_p": round(fisher(a[n]["passed"], a[n]["runs"] - a[n]["passed"], b[n]["passed"], b[n]["runs"] - b[n]["passed"]), 6)}
            for n in a}


def sign_test(a, b):
    """Test-level sign test: each test is one unit. Counts tests where main's pass rate is higher / lower / equal; two-sided exact binomial p over the non-tied."""
    d = [a[n]["passed"] / a[n]["runs"] - b[n]["passed"] / b[n]["runs"] for n in a if a[n]["runs"] and b[n]["runs"]]
    w, l = sum(x > 1e-12 for x in d), sum(x < -1e-12 for x in d)
    n, k = w + l, min(w, l)
    return {"main_higher": w, "other_higher": l, "ties": len(d) - n,
            "p": round(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n), 6)}


def table(a, b, bname=None, show_fails=False):
    names = list(a)
    w = max([4] + [len(n) for n in names])
    head = "%-*s  %9s %5s" % (w, "test", "passed", "%")
    if b is not None:
        head += "  | %9s %5s  | %6s" % ("other", "%", "delta")
    lines = [head]
    for n in names:
        x = a[n]
        line = "%-*s  %9s %4d%%" % (w, n, "%d/%d" % (x["passed"], x["runs"]), x["pct"])
        if b is not None:
            y = b[n]
            line += "  | %9s %4d%%  | %+5d%%" % ("%d/%d" % (y["passed"], y["runs"]), y["pct"], y["pct"] - x["pct"])
        lines.append(line)
        if x["errors"]:
            lines.append("  %d/%d passed, %d error%s (retried twice, not scored)" % (x["passed"], x["runs"], x["errors"], "s" * (x["errors"] > 1)))
        if "agree" in x:
            lines.append("  regex/claude agreement: %d/%d" % tuple(x["agree"]))
    if b is not None:
        lines.append("")
        for n, x in compare_stats(a, b).items():
            lines.append("%s: main %d/%d [%d-%d%%]  other %d/%d [%d-%d%%]  Fisher p = %.4f" % (
                n, *x["main"], *(round(100 * v) for v in x["wilson_main"]), *x["other"], *(round(100 * v) for v in x["wilson_other"]), x["fisher_p"]))
        s = sign_test(a, b)
        lines.append("sign test over %d tests: main higher %d, other higher %d, ties %d, p = %.4f" % (
            len(a), s["main_higher"], s["other_higher"], s["ties"], s["p"]))
    if show_fails:
        for tag, res in (("", a), (" [other]", b or {})):
            for n, x in res.items():
                for t in x["fails"]:
                    lines.append("FAIL %s%s: %s" % (n, tag, t.replace("\n", " ")[:300]))
    return "\n".join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "init":
        ip = argparse.ArgumentParser(prog="rulecheck init", description="draft a spec.json from a CLAUDE.md with one claude call")
        ip.add_argument("claude_md")
        ip.add_argument("-o", "--out", default="spec.json")
        ip.add_argument("--model", default="sonnet")
        ia = ip.parse_args(argv[1:])
        try:
            return init_spec(ia.claude_md, ia.out, ia.model) or 0
        except (OSError, subprocess.TimeoutExpired) as e:
            sys.exit("rulecheck init: %s" % e)
    ap = argparse.ArgumentParser(prog="rulecheck", description=__doc__)
    ap.add_argument("spec", nargs="?", default="rulecheck.json")
    ap.add_argument("--claude-md", default="CLAUDE.md")
    ap.add_argument("--compare", metavar="OTHER.md")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--min", type=float, default=100, help="minimum pass %% per test (default 100)")
    ap.add_argument("--timeout", type=int, default=180, help="seconds per run")
    ap.add_argument("--isolate", action="store_true", help="ignore user-level CLAUDE.md, settings, hooks, MCP")
    ap.add_argument("--prefill", metavar="FILE", help="first send FILE as a turn, then run each test as turn 2 (long-context test)")
    ap.add_argument("--fixture", metavar="DIR", help="copy this folder into each run's temp dir first (a real project to work in)")
    ap.add_argument("--judge", choices=["regex", "claude", "both"], default="regex", help="who decides pass/fail; both = claude's verdict, regex recorded and compared")
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--full", action="store_true", help="--json keeps each whole answer (default: first 300 characters)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--show-fails", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.spec) as fh:
            spec = json.load(fh)
        for p in [a.claude_md] + ([a.compare] if a.compare else []):
            open(p).close()
        if a.fixture and not os.path.isdir(a.fixture):
            raise OSError("--fixture %s is not a directory" % a.fixture)
        prefill = None
        if a.prefill:
            with open(a.prefill) as fh:
                prefill = fh.read()
    except (OSError, ValueError) as e:
        sys.exit("rulecheck: %s" % e)
    first = measure(spec, a.claude_md, a.jobs, a.timeout, a.isolate, prefill, a.fixture, 0 if a.full else 300, a.judge, a.judge_model)
    other = measure(spec, a.compare, a.jobs, a.timeout, a.isolate, prefill, a.fixture, 0 if a.full else 300, a.judge, a.judge_model) if a.compare else None
    if a.json:
        print(json.dumps({"results": first, "compare": other, **({"compare_stats": compare_stats(first, other), "sign_test": sign_test(first, other)} if other else {})}, indent=2))
    else:
        print(table(first, other, show_fails=a.show_fails))
    return 1 if any(x["pct"] < a.min or x["errors"] for r in (first, other or {}) for x in r.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
