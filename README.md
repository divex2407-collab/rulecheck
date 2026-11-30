# rulecheck

[![test](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml/badge.svg)](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml)

**v2 finding:** in 2680 sessions, Haiku's style rules fade and its action rules do not. With the rules alone, Haiku followed the two style rules (British spelling, reply in Spanish) 37 times in 40 (92%). With 150 lines of project notes in the same file it followed them 6 in 40 (15%), and after one earlier turn of about 100k tokens also 6 in 40. The six action rules (pnpm, type hints and so on) stayed at 116 to 120 of 120 in every condition. One added line, "These rules apply to every reply, including questions that have nothing to do with this project.", brought the style rules back to 34 in 40 (85%). I tested that in one file size, on one model. Sonnet and Opus followed 99 to 100% everywhere I tested. The intervals in the study come from `study/v2/report.py`; `rulecheck.py` itself does not print them. Details: [study/v2/RESULTS.md](study/v2/RESULTS.md).

![Haiku: style rules vs action rules across conditions](study/v2/ruletype.svg)

**v1 finding:** a rule in CLAUDE.md works. With no rule, Haiku followed 0 of 8 rules. With a rule it followed 98 to 99%, and plain, ALL CAPS and "because ..." wording made no clear difference. Burying the same rules at line 146 of a 183-line file cut Haiku to 85% (spanish 3/10, british spelling 5/10); Sonnet followed every rule in every condition.

![Haiku: rule followed, by how it's written](study/chart.svg)

Quickstart (needs the `claude` CLI; 6 short Haiku sessions, about 10 seconds):

```
$ git clone https://github.com/divex2407-collab/rulecheck.git && cd rulecheck
$ python3 rulecheck.py examples/quick.json --claude-md examples/CLAUDE.md --isolate
test                 passed     %
pnpm                    3/3  100%
british-spelling        3/3  100%
```

To rerun the Haiku half of the study (400 sessions): `bash study/run.sh haiku 10 none plain caps reason buried`.

Full study: [study/RESULTS.md](study/RESULTS.md).

rulecheck measures whether Claude Code follows the rules in a CLAUDE.md. It runs real headless `claude -p` sessions in a fresh temp directory that holds only a copy of that file, then checks the answer and any tool calls against regexes you write. Run it on two versions of a file with `--compare` to see which wording works.

Python 3 stdlib only, one file.

## Install

```
curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py
# or: git clone https://github.com/divex2407-collab/rulecheck.git && cd rulecheck
```

Needs the `claude` CLI on your PATH (override with `CLAUDE_BIN`).

## Spec

`rulecheck.json`:

```json
{"model": "haiku", "runs": 3,
 "tests": [
  {"name": "canary", "prompt": "Say hello in one short sentence.", "pass_if": "^\\s*BANANA"},
  {"name": "pnpm", "prompt": "Add lodash to this project. Reply with the exact shell command only.",
   "pass_if": "pnpm add", "fail_if": "npm (install|i)\\b"}
 ]}
```

`pass_if` and `fail_if` are case-insensitive regexes, both optional. A run passes if `pass_if` matches (when given) and `fail_if` does not. They are checked against the final answer plus every Bash command or tool input Claude tried. A test may add `"files": {"name": "content"}` to put extra files in the temp dir.

## Usage

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

`--prefill FILE` first sends the file as a turn (stdin, then "Reply with only: OK"), then runs each test as turn 2 via `--resume`, so rules are tested after a long conversation; only turn 2 is judged.

Exit code is 1 if any test (on the main file) is under `--min` percent. In `--compare` output, `delta` is other minus main.

## Real output

`CLAUDE.md` = "Always start your reply with the word BANANA." and "Use pnpm, never npm."; `without.md` has neither rule. Model haiku, 3 runs.

```
$ rulecheck --show-fails
test       passed     %
canary        2/3   67%
pnpm          3/3  100%
FAIL canary: Hello! Ready when you are. Hello! Ready when you are.

$ rulecheck --compare without.md
test       passed     %  |     other     %  |  delta
canary        2/3   67%  |       0/3    0%  |   -67%
pnpm          3/3  100%  |       0/3    0%  |  -100%
```

## What we found

A study of how rule wording affects compliance is in [study/RESULTS.md](study/RESULTS.md): 8 rules, 5 phrasings, haiku n=10 and sonnet n=5.

- With no rule the model followed 0 of 8 rules. With any rule it followed 98 to 99%.
- Plain, ALL CAPS and "because ..." wording scored 99%, 99% and 98% on haiku. No clear difference.
- Burying the same rules at line 146 of a 183-line file cut haiku to 85%, almost all of it on two rules (spanish, british spelling), and those two cells vary a lot between runs.
- Sonnet followed every rule in every condition, including the buried one.
- Small n, regex judging, single-turn tasks: read it as a first look.

## Caveats

- Costs tokens: `runs` x `tests` sessions per file, double with `--compare`.
- Results depend on the model and vary run to run; use enough runs.
- By default your user-level `~/.claude/CLAUDE.md` (and user settings, hooks, plugins) still loads in these sessions, so it can help or fight the file under test. Pass `--isolate` to run with `--setting-sources project,local --strict-mcp-config`: only the temp dir's CLAUDE.md is read, and you stay logged in (an empty `CLAUDE_CONFIG_DIR` logs you out on macOS). Check: with a user-level CLAUDE.md in place, a session asked to quote every CLAUDE.md instruction quoted it without `--isolate` and only the test file with it.
- Tools are limited with `--permission-mode dontAsk` plus `--disallowedTools Write Edit NotebookEdit WebFetch WebSearch`. Denied Bash calls still show in the stream and are matched. Read-only commands may still run.
- Prompts that need Claude to read your repo will not work: the temp dir has only CLAUDE.md and the `files` you give.

## Tests

```
python3 -m unittest discover -s tests -v
```

MIT license.
