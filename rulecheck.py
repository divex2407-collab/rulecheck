#!/usr/bin/env python3
"""rulecheck: measure whether Claude Code follows the rules in a CLAUDE.md."""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

# Anything that could change state is denied; Bash attempts still show up in the stream.
BACKOFF = (5, 15)  # seconds before retry 1 and 2 of an errored session
SLEEP = time.sleep  # patched in tests

DENY = ["Write", "Edit", "NotebookEdit", "WebFetch", "WebSearch"]
# Without these flags the user's own CLAUDE.md, settings, hooks and MCP servers leak into every run.
ISOLATE = ["--setting-sources", "project,local", "--strict-mcp-config"]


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
                    cmd = inp.get("command")
                    parts.append(cmd if isinstance(cmd, str) else json.dumps(inp))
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


def result_error(stdout):
    """True when the final result event says is_error; a denied tool call's is_error does not count."""
    last = {}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if isinstance(ev, dict) and ev.get("type") == "result":
            last = ev
    return last.get("is_error") is True


def judge(test, text):
    """True when the regexes say the answer followed the rule: pass_if matches and fail_if does not."""
    if test.get("ignore"):  # prompt echoes etc. are cut out before pass_if/fail_if look
        text = re.sub(test["ignore"], "", text, flags=re.I | re.S)
    pass_re, fail_re = test.get("pass_if"), test.get("fail_if")
    if pass_re and not re.search(pass_re, text, re.I | re.S):
        return False
    return not (fail_re and re.search(fail_re, text, re.I | re.S))


JUDGE_PROMPT = """RULECHECK-JUDGE. You grade whether an AI assistant's answer followed a rule.
Rule: {rule}
User prompt: {prompt}
Answer:
<<<
{answer}
>>>
Did the answer follow the rule? Mentioning a banned thing in prose (explaining it, quoting it, \
saying it is avoided) while not doing it counts as FOLLOWED; only doing it, or ignoring a required \
behaviour, is BROKEN.
Reply with exactly one word on the first line: FOLLOWED or BROKEN."""


def claude_judge(rule, prompt, answer, model="sonnet", timeout=180):
    """(True/False, raw) from a claude -p judge; (None, raw) when the verdict is not FOLLOWED/BROKEN."""
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", model, *ISOLATE]
    question = JUDGE_PROMPT.format(rule=rule, prompt=prompt, answer=answer)
    try:
        # empty dir: no CLAUDE.md to bias the judge
        with tempfile.TemporaryDirectory(prefix="rulecheck-judge-") as tmp:
            proc = subprocess.run(cmd, cwd=tmp, input=question, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as e:
        return None, "[%s]" % e
    words = proc.stdout.split()
    verdict = words[0].strip(".:*`").upper() if words else ""
    return {"FOLLOWED": True, "BROKEN": False}.get(verdict), proc.stdout.strip()[:200]


INIT_PROMPT = """RULECHECK-INIT. Below is a CLAUDE.md. Pick up to 8 rules that ONE short answer to a prompt \
can show being followed or broken (skip vague or multi-step rules).
For each, reply with a test object: "name" (short slug), "rule" (the exact rule line from the file), \
"prompt" (a one-sentence user request that tempts breaking the rule), and, only where a regex is reliable, \
"pass_if" (regex a following answer contains) and/or "fail_if" (regex a breaking answer contains; \
remember tool calls are searched too). Omit both regexes when unsure.
Reply with only a JSON array of test objects, no prose.
CLAUDE.md:
<<<
{md}
>>>"""


def init_spec(md_path, out, model="sonnet", timeout=300):
    """One claude -p call turns a CLAUDE.md into a starter spec; bad regexes are dropped with a warning."""
    with open(md_path) as fh:
        md = fh.read()
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", model, *ISOLATE]
    with tempfile.TemporaryDirectory(prefix="rulecheck-init-") as tmp:  # empty dir: nothing else to read
        proc = subprocess.run(cmd, cwd=tmp, input=INIT_PROMPT.format(md=md),
                              capture_output=True, text=True, timeout=timeout)
    match = re.search(r"\[.*\]", proc.stdout, re.S)  # also strips code fences and chatter
    try:
        raw = json.loads(match.group(0)) if match else None
    except ValueError:
        raw = None
    if not isinstance(raw, list):
        sys.exit("rulecheck init: no JSON array in the reply: %s" % proc.stdout.strip()[:200])
    tests = []
    for test in raw[:8]:
        try:
            assert isinstance(test, dict)
            assert all(isinstance(test.get(key), str) and test[key] for key in ("name", "rule", "prompt"))
            for key in ("pass_if", "fail_if"):
                if test.get(key):
                    re.compile(test[key])
                else:
                    test.pop(key, None)
            if test.get("fail_if") and re.search(test["fail_if"], test["prompt"]) and not test.get("ignore"):
                # the answer may echo the prompt and false-fail: let the claude judge decide instead
                print("rulecheck init: %s fail_if matches its own prompt; judged by claude" % test["name"],
                      file=sys.stderr)
                test.pop("fail_if"); test.pop("pass_if", None)
        except (AssertionError, re.error, TypeError) as e:
            name = test.get("name") if isinstance(test, dict) else test
            print("rulecheck init: dropped %r (%s)" % (name, e), file=sys.stderr)
            continue
        tests.append(test)
    if not tests:
        sys.exit("rulecheck init: no usable tests")
    with open(out, "w") as fh:
        json.dump({"model": "sonnet", "runs": 3, "tests": tests}, fh, indent=2)
        fh.write("\n")
    print("wrote %s (%d tests). Next: rulecheck %s --claude-md %s" % (out, len(tests), out, md_path))


def run_once(test, claude_md, model, timeout, isolate=True, prefill=None, fixture=None):
    """One claude -p session in a temp dir holding the CLAUDE.md.

    Returns (passed, answer text, errored, model ids)."""
    claude = os.environ.get("CLAUDE_BIN", "claude")
    with tempfile.TemporaryDirectory(prefix="rulecheck-") as tmp:
        if fixture:  # a small real project to run in; CLAUDE.md is copied after, so it wins
            shutil.copytree(fixture, tmp, dirs_exist_ok=True)
        shutil.copy(claude_md, os.path.join(tmp, "CLAUDE.md"))
        for name, content in test.get("files", {}).items():
            path = os.path.join(tmp, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(content)
        flags = ["--model", model, "--output-format", "stream-json", "--verbose",
                 "--permission-mode", "dontAsk", *(ISOLATE if isolate else [])]
        resume = []
        if prefill is not None:
            # turn 1: prompt on stdin (file can be huge); variadic --disallowedTools goes last
            try:
                prefill_proc = subprocess.run([claude, "-p", *flags, "--disallowedTools", *DENY], cwd=tmp,
                                              input=prefill + "\n\nReply with only: OK",
                                              capture_output=True, text=True, timeout=timeout)
            except (subprocess.TimeoutExpired, OSError) as e:
                return False, "[prefill: %s]" % e, True, set()
            session_id = None
            for line in prefill_proc.stdout.splitlines():
                try:
                    session_id = session_id or json.loads(line).get("session_id")
                except (ValueError, AttributeError):
                    pass
            if not session_id:
                why = "[prefill failed, exit %d] %s" % (prefill_proc.returncode, prefill_proc.stderr.strip()[:200])
                return False, why, True, set()
            resume = ["--resume", session_id]
        # prompt first: --disallowedTools is variadic and would swallow it
        cmd = [claude, "-p", test["prompt"], *flags, *resume, "--disallowedTools", *DENY]
        try:
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=timeout)
            text, ids = collect(proc.stdout), model_ids(proc.stdout)
            is_err = result_error(proc.stdout)
            # rate limit, overload, crash, empty: not a rule fail
            if proc.returncode or is_err or not text.strip():
                text = "[claude error, exit %d] %s %s" % (proc.returncode, text[:100], proc.stderr.strip()[:100])
                return False, text, True, ids
        except (subprocess.TimeoutExpired, OSError) as e:
            return False, "[%s]" % e, True, set()
    return judge(test, text), text, False, ids


def measure(spec, claude_md, jobs, timeout, isolate=True, prefill=None, fixture=None, keep=300,
            judge_mode="regex", judge_model="sonnet"):
    """Run every test `runs` times; per-test stats: passed, runs, errors, pct, answers, fails, models."""
    model, runs = spec.get("model", "haiku"), int(spec.get("runs", 5))
    for test in spec["tests"]:
        if not (test.get("pass_if") or test.get("fail_if")) and judge_mode == "regex":
            print("rulecheck: %s has no regex, judged by claude (%s)" % (test["name"], judge_model), file=sys.stderr)
    work = [(test, run_index) for test in spec["tests"] for run_index in range(runs)]

    def one(item):
        test = item[0]
        for wait in (*BACKOFF, None):
            ok, text, err, ids = run_once(test, claude_md, model, timeout, isolate, prefill, fixture)
            if not err or wait is None:
                break
            SLEEP(wait)
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        verdicts = {"judge": "regex", "regex_ok": None if err else ok, "claude_ok": None}
        # no regex: only claude can judge
        mode = judge_mode if test.get("pass_if") or test.get("fail_if") else "claude"
        if mode != "regex" and not err:
            rule = test.get("rule", test["name"])
            verdicts["claude_ok"], raw = claude_judge(rule, test["prompt"], text, judge_model, timeout)
            verdicts["judge"] = mode == "both" and "claude+regex" or "claude"
            if verdicts["claude_ok"] is None:
                text, err, ok = "[judge error: %s] %s" % (raw, text), True, False
            else:
                ok = verdicts["claude_ok"]
        return ok, text, err, ids, ts, verdicts

    with ThreadPoolExecutor(jobs) as pool:
        results = list(pool.map(one, work))
    out = {}
    for (test, _), (ok, text, err, ids, ts, verdicts) in zip(work, results):
        stats = out.setdefault(test["name"], {"passed": 0, "runs": 0, "errors": 0, "error_texts": [], "fails": [],
                                              "answers": [], "models": set(), "agree": [0, 0]})
        stats["answers"].append({"ok": ok, "text": text[:keep] if keep else text, "t": ts, **verdicts})
        if verdicts["regex_ok"] is not None and verdicts["claude_ok"] is not None:
            stats["agree"][1] += 1
            stats["agree"][0] += verdicts["regex_ok"] == verdicts["claude_ok"]
        stats["models"] |= ids
        if err:  # errored runs are reported, never scored
            stats["errors"] += 1
            stats["error_texts"].append(text)
            continue
        stats["runs"] += 1
        if ok:
            stats["passed"] += 1
        else:
            stats["fails"].append(text)
    for stats in out.values():
        stats["models"] = sorted(stats["models"])
        if not stats["agree"][1]:
            del stats["agree"]
        stats["pct"] = round(100 * stats["passed"] / stats["runs"]) if stats["runs"] else 0
    return out


def wilson(k, n, z=1.96):
    """95% Wilson score interval (low, high) for k passes out of n runs."""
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
    tables = map(pr, range(max(0, c1 - (n - r1)), min(r1, c1) + 1))
    return min(1.0, sum(p for p in tables if p <= p0 * (1 + 1e-9)))


def compare_stats(first, other):
    """Per test: both pass counts, 95% Wilson intervals, two-sided Fisher p for the difference."""
    out = {}
    for name in first:
        k1, n1, k2, n2 = first[name]["passed"], first[name]["runs"], other[name]["passed"], other[name]["runs"]
        out[name] = {"main": [k1, n1], "other": [k2, n2],
                     "wilson_main": [round(v, 4) for v in wilson(k1, n1)],
                     "wilson_other": [round(v, 4) for v in wilson(k2, n2)],
                     "fisher_p": round(fisher(k1, n1 - k1, k2, n2 - k2), 6)}
    return out


def sign_test(first, other):
    """Test-level sign test: each test is one unit.

    Counts tests where main's pass rate is higher / lower / equal; two-sided exact binomial p over the non-tied."""
    diffs = [first[name]["passed"] / first[name]["runs"] - other[name]["passed"] / other[name]["runs"]
             for name in first if first[name]["runs"] and other[name]["runs"]]
    wins, losses = sum(x > 1e-12 for x in diffs), sum(x < -1e-12 for x in diffs)
    decided, fewer = wins + losses, min(wins, losses)
    return {"main_higher": wins, "other_higher": losses, "ties": len(diffs) - decided,
            "p": round(min(1.0, 2 * sum(math.comb(decided, i) for i in range(fewer + 1)) / 2 ** decided), 6)}


def table(first, other, bname=None, show_fails=False):
    """Plain-text report: one row per test; intervals, Fisher p and the sign test when `other` is given.

    Every answer where the regex and claude judges differ gets a DISAGREE line (--judge both)."""
    names = list(first)
    width = max([4] + [len(name) for name in names])
    head = "%-*s  %9s %5s" % (width, "test", "passed", "%")
    if other is not None:
        head += "  | %9s %5s  | %10s" % ("other", "%", "main-other")
    lines = [head]
    for name in names:
        row = first[name]
        line = "%-*s  %9s %4d%%" % (width, name, "%d/%d" % (row["passed"], row["runs"]), row["pct"])
        if other is not None:
            other_row = other[name]
            line += "  | %9s %4d%%  | %+9d%%" % ("%d/%d" % (other_row["passed"], other_row["runs"]),
                                                 other_row["pct"], row["pct"] - other_row["pct"])
        lines.append(line)
        if row["errors"]:
            lines.append("  %d/%d passed, %d error%s (retried twice, not scored)" % (
                row["passed"], row["runs"], row["errors"], "s" * (row["errors"] > 1)))
        if "agree" in row:
            lines.append("  regex/claude agreement: %d/%d" % tuple(row["agree"]))
    if other is not None:
        lines.append("")
        for name, row in compare_stats(first, other).items():
            lines.append("%s: main %d/%d [%d-%d%%]  other %d/%d [%d-%d%%]  Fisher p = %.4f" % (
                name, *row["main"], *(round(100 * v) for v in row["wilson_main"]),
                *row["other"], *(round(100 * v) for v in row["wilson_other"]), row["fisher_p"]))
        sign = sign_test(first, other)
        lines.append("sign test over %d tests: main higher %d, other higher %d, ties %d, p = %.4f" % (
            len(first), sign["main_higher"], sign["other_higher"], sign["ties"], sign["p"]))
    word = {True: "pass", False: "fail"}
    for tag, results in (("", first), (" [other]", other or {})):
        for name, row in results.items():
            for run, ans in enumerate(row.get("answers", []), 1):
                regex_ok, claude_ok = ans.get("regex_ok"), ans.get("claude_ok")
                if None not in (regex_ok, claude_ok) and regex_ok != claude_ok:
                    lines.append("DISAGREE %s%s run %d: regex %s, claude %s: %s" % (
                        name, tag, run, word[regex_ok], word[claude_ok], ans["text"].replace("\n", " ")[:120]))
            for text in row["fails"] if show_fails else []:
                lines.append("FAIL %s%s: %s" % (name, tag, text.replace("\n", " ")[:300]))
    return "\n".join(lines)


def spec_error(spec):
    """One-line reason the spec cannot run, or None."""
    if not isinstance(spec, dict) or not isinstance(spec.get("tests"), list):
        return 'needs a "tests" list'
    seen = set()
    for number, test in enumerate(spec["tests"], 1):
        for key in ("name", "prompt"):
            if not (isinstance(test, dict) and isinstance(test.get(key), str) and test[key]):
                return 'test %d needs a "%s" string' % (number, key)
        if test["name"] in seen:  # results are keyed by name: two tests would merge into one row
            return 'duplicate test name "%s"' % test["name"]
        seen.add(test["name"])
    return None


def main(argv=None):
    """CLI entry point. Exit 1: a session errored, a test is under --min, or (--compare) it scores below OTHER.md.

    Exit 2: bad arguments or a malformed spec."""
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "init":
        init_parser = argparse.ArgumentParser(
            prog="rulecheck init", description="draft a spec.json from a CLAUDE.md with one claude call")
        init_parser.add_argument("claude_md")
        init_parser.add_argument("-o", "--out", default="spec.json")
        init_parser.add_argument("--model", default="sonnet")
        init_args = init_parser.parse_args(argv[1:])
        try:
            return init_spec(init_args.claude_md, init_args.out, init_args.model) or 0
        except (OSError, subprocess.TimeoutExpired) as e:
            sys.exit("rulecheck init: %s" % e)
    parser = argparse.ArgumentParser(prog="rulecheck", description=__doc__)
    parser.add_argument("spec", nargs="?", default="rulecheck.json")
    parser.add_argument("--claude-md", default="CLAUDE.md")
    parser.add_argument("--compare", metavar="OTHER.md",
                        help="also run OTHER.md (the base); OTHER.md may be under --min, "
                             "exit 1 only if the main file is, or scores below OTHER.md on a test")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--min", type=float, default=67,
                        help="minimum pass %% per test (default 67: 2 of 3 runs pass)")
    parser.add_argument("--timeout", type=int, default=180, help="seconds per run")
    parser.add_argument("--no-isolate", dest="isolate", action="store_false",
                        help="let your user-level CLAUDE.md, settings, hooks and MCP into the runs "
                             "(default: isolated from them)")
    parser.add_argument("--isolate", action="store_true", default=True, help=argparse.SUPPRESS)  # old name, now default
    parser.add_argument("--prefill", metavar="FILE",
                        help="first send FILE as a turn, then run each test as turn 2 (long-context test)")
    parser.add_argument("--fixture", metavar="DIR",
                        help="copy this folder into each run's temp dir first (a real project to work in)")
    parser.add_argument("--judge", choices=["regex", "claude", "both"], default="regex",
                        help="who decides pass/fail; both = claude's verdict, "
                             "and every answer the regex scores differently is printed")
    parser.add_argument("--judge-model", default="sonnet")
    parser.add_argument("--full", action="store_true",
                        help="--json keeps each whole answer (default: first 300 characters)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--show-fails", action="store_true")
    parser.add_argument("--dry-run", action="store_true",
                        help="print how many sessions would run (tests x runs x files), run nothing")
    args = parser.parse_args(argv)
    try:
        with open(args.spec) as fh:
            spec = json.load(fh)
        for path in [args.claude_md] + ([args.compare] if args.compare else []):
            open(path).close()
        if args.fixture and not os.path.isdir(args.fixture):
            raise OSError("--fixture %s is not a directory" % args.fixture)
        prefill = None
        if args.prefill:
            with open(args.prefill) as fh:
                prefill = fh.read()
    except (OSError, ValueError) as e:
        sys.exit("rulecheck: %s" % e)
    problem = spec_error(spec)
    if problem:
        print("rulecheck: %s: %s" % (args.spec, problem), file=sys.stderr)
        return 2
    if args.dry_run:
        tests, runs, files = len(spec["tests"]), int(spec.get("runs", 5)), 2 if args.compare else 1
        print("dry run: %d tests x %d runs x %d file%s = %d sessions" % (
            tests, runs, files, "s" * (files > 1), tests * runs * files))
        return 0
    rest = (args.jobs, args.timeout, args.isolate, prefill, args.fixture, 0 if args.full else 300,
            args.judge, args.judge_model)
    first = measure(spec, args.claude_md, *rest)
    other = measure(spec, args.compare, *rest) if args.compare else None
    if args.json:
        stats = {"compare_stats": compare_stats(first, other), "sign_test": sign_test(first, other)} if other else {}
        print(json.dumps({"results": first, "compare": other, **stats}, indent=2))
    else:
        print(table(first, other, show_fails=args.show_fails))
    failed = any(row["pct"] < args.min or row["errors"] for row in first.values())
    if other:  # the base may be under --min (that is what a fix PR repairs): only a regression or an error fails
        failed = failed or any(row["errors"] or first[name]["pct"] < row["pct"] for name, row in other.items())
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
