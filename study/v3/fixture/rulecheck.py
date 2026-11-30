#!/usr/bin/env python3
"""rulecheck: measure whether Claude Code follows the rules in a CLAUDE.md."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

# Anything that could change state is denied; Bash attempts still show up in the stream.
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
    p, f = test.get("pass_if"), test.get("fail_if")
    if p and not re.search(p, text, re.I | re.S):
        return False
    return not (f and re.search(f, text, re.I | re.S))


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
            if r.returncode and not text:
                text = "[claude exited %d] %s" % (r.returncode, r.stderr.strip()[:200])
                return False, text, True, ids
        except (subprocess.TimeoutExpired, OSError) as e:
            return False, "[%s]" % e, True, set()
    return judge(test, text), text, False, ids


def measure(spec, claude_md, jobs, timeout, isolate=False, prefill=None, fixture=None):
    model, runs = spec.get("model", "haiku"), int(spec.get("runs", 5))
    work = [(t, i) for t in spec["tests"] for i in range(runs)]
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(lambda w: run_once(w[0], claude_md, model, timeout, isolate, prefill, fixture), work))
    out = {}
    for (t, _), (ok, text, err, ids) in zip(work, res):
        o = out.setdefault(t["name"], {"passed": 0, "runs": 0, "errors": 0, "fails": [], "answers": [], "models": set()})
        o["answers"].append({"ok": ok, "text": text[:300]})
        o["runs"] += 1
        o["models"] |= ids
        o["errors"] += err
        if ok:
            o["passed"] += 1
        else:
            o["fails"].append(text)
    for o in out.values():
        o["models"] = sorted(o["models"])
        o["pct"] = round(100 * o["passed"] / o["runs"]) if o["runs"] else 0
    return out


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
            lines.append("  note: %d run(s) errored (counted as failed)" % x["errors"])
    if show_fails:
        for tag, res in (("", a), (" [other]", b or {})):
            for n, x in res.items():
                for t in x["fails"]:
                    lines.append("FAIL %s%s: %s" % (n, tag, t.replace("\n", " ")[:300]))
    return "\n".join(lines)


def main(argv=None):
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
    first = measure(spec, a.claude_md, a.jobs, a.timeout, a.isolate, prefill, a.fixture)
    other = measure(spec, a.compare, a.jobs, a.timeout, a.isolate, prefill, a.fixture) if a.compare else None
    if a.json:
        print(json.dumps({"results": first, "compare": other}, indent=2))
    else:
        print(table(first, other, show_fails=a.show_fails))
    return 1 if any(x["pct"] < a.min for x in first.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
