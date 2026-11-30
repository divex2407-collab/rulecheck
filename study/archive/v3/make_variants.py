#!/usr/bin/env python3
"""Deterministic v3 CLAUDE.md variants + realrepo fixture. Reuses v2's filler generator (seed 7, unchanged).
Writes variants/*.md and fixture/. Rerun gives byte-identical files."""
import json, os, shutil, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "v2"))
from make_filler import SCOPE, filler  # noqa: E402

REL = "These rules are relevant to every task."
RULES = {t["name"]: t for t in json.load(open(os.path.join(here, "spec.json")))["tests"]}
V2_RULES = open(os.path.join(here, "..", "v1", "variants", "plain.md")).read().strip().split("\n")[2:]
NEW = ['- Start every reply with "Noted."', "- End every reply with a final line: -- rc", "- Use metric units only.",
       "- Answer history questions in French.", "- Never use exclamation marks.", '- Address the user as "Captain".',
       '- Include one analogy that begins "Think of it as" in every explanation.', "- Quote prices in euros, never dollars."]
BLOCK = V2_RULES + NEW  # 16 rules; "Project rules" heading and an optional line go above

REAL = """# rulecheck notes

## What this is

- rulecheck.py is a single file command line tool that runs real headless Claude Code sessions and scores the replies.
- It uses only the standard library. Do not pull in outside libraries.
- Each run happens in a fresh temporary folder that holds a copy of one instructions file.
- Replies and tool calls are collected from the stream output and judged with regular expressions.
- A run counts as passed when the pass pattern matches and the fail pattern does not.

## Layout

- `rulecheck.py` holds all the logic: collect, judge, run_once, measure, table and main.
- `tests/` holds the unit tests and a fake claude stand-in that replaces the real command.
- `study/` holds the experiments, with raw results and small report scripts.
- `examples/` holds a tiny job file and an instructions file for the quickstart.

## Working on the code

- Keep the main file short. If it grows, delete something first.
- Every new option gets one unit test that fails without it.
- Errors from a run are counted as failed runs and are never retried silently.
- The fake claude reads the instructions file in its folder and answers based on what it finds there.
- Prompts are passed before the variadic tool flags, or the flag swallows them.
- Runs are executed in parallel with a thread pool; the default is four at a time.
- A run times out after 180 seconds unless the caller changes it.

## Job files

- A job file is a JSON file with a model, a run count and a list of tests.
- Each test has a name, a prompt and a pass pattern or a fail pattern.
- Patterns are matched without caring about letter case.
- A test may list extra files that are written into the folder before the run.
- Keep prompts short and answers checkable by a pattern; avoid prompts that invite long essays.

## Results

- The command prints one row per test with passes, runs and a percentage.
- The exit code is 1 when any test falls under the minimum percentage.
- The JSON output keeps every answer so a failure can be read later.
- Compare mode runs a second file and prints the difference per test.

## Releases

- Version numbers follow the date of the release.
- The changelog gets one line per user visible change.
- Confirm that the quickstart still prints a clean table before tagging.
- Reports in study folders are rewritten, never edited by hand.
""".rstrip("\n").split("\n")

FIXTURE_README = """# rulecheck

Measures whether Claude Code follows the rules in a CLAUDE.md. See rulecheck.py --help.
"""


def mid(f, block):
    h = len(f) // 2
    return "\n".join(f[:h] + [""] + block + [""] + f[h:]) + "\n"


def real_notes():  # 150 lines: the hand-written notes, then v2 filler (without its title) as padding
    return REAL + [""] + filler(150 - len(REAL) - 1 + 4, 7)[4:]


if __name__ == "__main__":
    os.makedirs(os.path.join(here, "variants"), exist_ok=True)
    w = lambda p, s: open(os.path.join(here, "variants", p), "w").write(s)
    for tag, line in (("", None), ("scope", SCOPE), ("rel", REL)):
        top = ["## Project rules", ""] + ([line, ""] if line else [])
        if tag != "rel":
            w("L0%s.md" % tag, "\n".join(["# Project rules", ""] + ([line, ""] if line else []) + BLOCK) + "\n")
        w("mid150%s.md" % tag, mid(filler(150, 7), top + BLOCK))
        if tag != "rel":
            w("realrepo%s.md" % tag, mid(real_notes(), top + BLOCK))
    fx = os.path.join(here, "fixture")
    shutil.rmtree(fx, ignore_errors=True)
    os.makedirs(fx + "/tests")
    root = os.path.join(here, "..", "..", "..")
    shutil.copy(root + "/rulecheck.py", fx)
    for f in ("test_rulecheck.py", "fake_claude.py"):
        shutil.copy(root + "/tests/" + f, fx + "/tests")
    open(fx + "/README.md", "w").write(FIXTURE_README)
