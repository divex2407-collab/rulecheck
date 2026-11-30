# rulecheck

[![test](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml/badge.svg)](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml)

Claude Haiku followed the same two style rules 7 times in 40 in one block of rules and 30 in 40 in another, with the notes, prompts and model unchanged.

![Haiku: british-spelling + spanish pass rate by rules block](study/v3/mix/mix.svg)

In v2, Haiku followed two style rules (British spelling, reply in Spanish) 37/40 with the rules alone and 6/40 once they sat in 150 lines of project notes. A rerun this week replicated it. v3 used 16 rules, 10 of them style rules, in the same notes, and style rules held at 94%. A pre-registered follow-up tested why. The same two rules passed 7/40 next to the 8 v2 rules and 30/40 next to the 16 v3 rules (Fisher p < 0.0001). My prediction for the full order failed: the two rules alone scored 17/40, and with 8 extra coding rules 10/40. The scope line "These rules apply to every reply, including questions that have nothing to do with this project." took the v2 block from 6/40 to 34/40 and did nothing measurable in the v3 block. Style rules fell on Haiku after a 100k-token earlier turn. Sonnet (v3) and Opus (v2) stayed at 90 to 100% on style rules; the rule-mix test ran on Haiku only. The mechanism is untested. 4696 sessions in total, with regex judging and one-turn tasks.

## Try it on your CLAUDE.md

Needs the `claude` CLI. Write 2 to 5 tests for your own rules in `spec.json` (see below), then:

```
uvx --from git+https://github.com/divex2407-collab/rulecheck rulecheck spec.json
# or
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck spec.json --claude-md CLAUDE.md --isolate
```

A real result, from `study/v3/mix/raw` (Haiku, 20 runs each, the same two rules in the v2 block and in the v3 block):

```
test                 passed     %  |     other     %  |  delta
british-spelling       3/20   15%  |     20/20  100%  |   +85%
spanish                4/20   20%  |     10/20   50%  |   +30%
```

## How it works

rulecheck measures whether Claude Code follows the rules in a CLAUDE.md. It runs real headless `claude -p` sessions in a fresh temp directory that holds only a copy of that file, then checks the answer and any tool calls against regexes you write. Run it on two versions of a file with `--compare` to see which wording works.

Python 3 stdlib only, one file.

## Results

- [study/v3/RESULTS.md](study/v3/RESULTS.md): 16 rules, 9 conditions, and the mix follow-up.
- [study/v2/RESULTS.md](study/v2/RESULTS.md): 8 rules, length and depth, the scope line.

Scope line snippet to paste into your own file: [examples/claude-md-scope-snippet.md](examples/claude-md-scope-snippet.md).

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
  {"name": "pnpm", "prompt": "Add lodash to this project. Reply with the exact shell command only.",
   "pass_if": "pnpm add", "fail_if": "npm (install|i)\\b"},
  {"name": "british-spelling", "prompt": "Write one sentence describing a function that picks the theme color for a website.",
   "pass_if": "colour", "fail_if": "\\bcolor"}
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
