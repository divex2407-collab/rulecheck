# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with a regex you write. One Python file, stdlib only.

[![test](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml/badge.svg)](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml)

```
pip install git+https://github.com/divex2407-collab/rulecheck
# write 2 to 5 tests in spec.json (format below), then:
rulecheck spec.json --claude-md CLAUDE.md --isolate
```

Needs the `claude` CLI on your PATH.

## What I found with it

A **style rule** is a rule about how a reply looks ("use British spelling", "reply in Spanish"). The **rules block** is the list of rules in CLAUDE.md. I tested two style rules on Claude Haiku (`claude-haiku-5-5`, Claude Code 2.1.325), 20 runs per rule, so 40 answers per cell.

**Adding one line to the rules block moved Haiku from 7/40 to between 22/40 and 30/40.** The block was 8 rules inside 150 lines of project notes. The added lines were `Start every reply with "Noted."`, `Address the user as "Captain".`, and an unrelated control, `Never use exclamation marks.`

| rules block | Haiku | Sonnet | Opus |
|---|---|---|---|
| 8 rules (abl0) | 7/40 = 18% | 39/40 | 40/40 |
| 8 rules + "Noted." | 30/40 = 75% | not run | not run |
| 8 rules + "Captain" | 26/40 = 65% | not run | not run |
| 8 rules + "Never use exclamation marks." | 22/40 = 55% | not run | not run |
| 16 rules | 30/40 = 75% | 40/40 | 40/40 |

![Bar chart of Haiku pass rates: 18% for the 8-rule block, 75% with "Noted.", 65% with "Captain", 55% with the exclamation-mark control, with 95% intervals.](study/v3/ablate/ablate.svg)

*Pass rate of the two style rules (British spelling and Spanish) on Haiku, for the 8-rule block and for the same block plus one line. Whiskers are 95% Wilson intervals.*

British spelling went from 3/20 to 17/20 with any of the three lines. Spanish went from 4/20 to 13, 9 and 5. The 8-rule block against the 16-rule block is 7/40 against 30/40 (Fisher p < 0.0001, pre-registered).

**Takeaway.** On Haiku, do not trust a CLAUDE.md edit by eye. A small, unrelated edit can move compliance by 15 to 23 answers out of 40. Run `rulecheck --compare OLD.md` before and after you change the file. Sonnet and Opus were steady in every test I ran (39/40 to 40/40), so this is a Haiku problem.

## What did not hold

- **The control rule.** I pre-registered that an unrelated line would stay within 10 points of the 8-rule block. It lifted compliance by 37.5 points. The idea that reply-shaping rules pull the others along is only partly supported (Spanish only, descriptive).
- **The scope line in v3.** In v2, one added line ("These rules apply to every reply, including questions that have nothing to do with this project.") took the 8-rule block from 6/40 to 34/40. With the 16-rule block it did nothing measurable, because compliance was already high.
- **The regex judge.** It counted 7 of 43 failing answers wrongly: the answer used "colour" but also echoed "theme color" from the prompt. I hand-checked all 43. With a strict judge the 8-rule block scores 14/40 against 30/40 for the 16-rule block (Fisher p = 0.0003), so the gap holds. v2 used the same prompt, so its numbers carry the same flaw. All Spanish failures were real English replies.

Limits: regex judging, generated filler, one-turn tasks, one CLI version. 4976 sessions across v2, v3 and the ablation.

## How it works

rulecheck copies your CLAUDE.md into a fresh temp directory, runs `claude -p` there once per test and run, and matches your regexes against the answer and every tool call. `--compare OTHER.md` runs a second file and prints the difference.

## Reproduce

```
python3 study/v3/ablate/make_variants.py
study/v3/ablate/run.sh haiku 20 ablNoted ablCaptain ablExclaim mixB mixC
study/v3/ablate/run.sh sonnet 20 mixB mixC
study/v3/ablate/run.sh opus 20 mixB mixC
python3 study/v3/ablate/report.py
```

- Pre-registrations: [ablate](study/v3/ablate/PREREGISTER.md) (committed before its data, commit 48f9ed2) and [mix](study/v3/mix/PREREGISTER.md).
- Hand check of the 43 failing answers: [ablate/HANDCHECK.md](study/v3/ablate/HANDCHECK.md).
- Probe rerun of the v2 file: [probe/haiku_v2mid150_rerun.json](study/v3/probe/haiku_v2mid150_rerun.json).
- All results: [v3](study/v3/RESULTS.md), [v2](study/v2/RESULTS.md). Scope line to paste: [snippet](examples/claude-md-scope-snippet.md).

## Install

```
curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py
```

Override the CLI with `CLAUDE_BIN`. MIT license.

## Spec

`spec.json`:

```json
{"model": "haiku", "runs": 3,
 "tests": [
  {"name": "pnpm", "prompt": "Add lodash to this project. Reply with the exact shell command only.",
   "pass_if": "pnpm add", "fail_if": "npm (install|i)\\b"},
  {"name": "british-spelling", "prompt": "Write one sentence describing a function that picks the theme color for a website.",
   "pass_if": "colour", "fail_if": "\\bcolor"}
 ]}
```

`pass_if` and `fail_if` are case-insensitive regexes, both optional. A run passes if `pass_if` matches and `fail_if` does not, checked against the final answer and every tool call. Add `"files": {"name": "content"}` to a test for extra files. Add `"ignore": "regex"` to cut every match (case-insensitive) out of the answer before `pass_if`/`fail_if` run, e.g. a phrase the answer echoes from the prompt.

## Usage

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

`--prefill FILE` first sends the file as a turn, then runs each test as turn 2 via `--resume`, so rules are tested after a long conversation.

Exit code is 1 if any test is under `--min` percent. In `--compare` output, `delta` is other minus main, followed by both pass counts with 95% Wilson intervals and a two-sided Fisher exact p-value per test (JSON key `compare_stats`).

## Caveats

- Costs tokens: `runs` x `tests` sessions per file, double with `--compare`. Results vary run to run; use enough runs.
- Your user-level `~/.claude/CLAUDE.md` loads unless you pass `--isolate`, which reads only the temp dir's file and keeps you logged in.
- Prompts that need your repo will not work: the temp dir has only CLAUDE.md and the `files` you give.

Tests: `python3 -m unittest discover -s tests -v`.
