# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with a regex you write. One Python file, stdlib only.

[![test](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml/badge.svg)](https://github.com/divex2407-collab/rulecheck/actions/workflows/test.yml)

```
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck spec.json --claude-md CLAUDE.md --isolate
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # delta, 95% Wilson intervals, Fisher p per test
```

`spec.json` holds 2 to 5 tests; `ignore` cuts a phrase the answer echoes from the prompt before matching:

```json
{"model": "haiku", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

Needs the `claude` CLI on your PATH.

## Finding

On Haiku, adding `Start every reply with "Noted."` to an 8-rule CLAUDE.md raised two style rules from 45% to 76%. It won in 23 of 25 non-tied prompt x filler cells (sign test p<0.0001), replicated across 5 prompts per rule and 3 filler files. A blank-line edit moved nothing (45% vs 45%). An unrelated rule (`Never use exclamation marks.`) was not significant overall (53%, 12 vs 5 cells, p=0.14), with a signal in British spelling only.

A **style rule** is about how a reply looks (British spelling; reply in Spanish). The **rules block** is the list of 8 rules, placed in 150 lines of generated project notes. Haiku is `claude-haiku-5-5`, Claude Code 2.1.325, 4 runs per prompt, 10 prompts, 3 filler seeds.

| condition | pooled passes/n (95% Wilson) | british | spanish | cells up / down vs base | sign p |
|---|---|---|---|---|---|
| base | 54/120 = 45% [36-54] | 34/60 | 20/60 | | |
| + "Noted." | 91/120 = 76% [67-83] | 46/60 | 45/60 | 23 / 2 | <0.0001 |
| + no exclamation marks | 64/120 = 53% [44-62] | 41/60 | 23/60 | 12 / 5 | 0.1435 |
| + blank line (null) | 54/120 = 45% [36-54] | 30/60 | 24/60 | 9 / 12 | 0.6636 |

![Bar chart of Haiku pooled pass rates for the two style rules: base 45%, Noted 76%, exclamation control 53%, blank-line null 45%, with 95% Wilson whiskers.](study/v4/v4.svg)

*Pooled pass rate over 120 answers per bar, 95% Wilson whiskers. Cells are (filler seed, prompt) pairs; ties are dropped from the sign test.*

Sonnet and Opus passed 39/40 and 40/40 on this block in [v3](study/v3/ablate/ablate.svg), so this is a Haiku effect.

## How we got here

- v2 found a big drop in Haiku's style rules with one prompt and one filler file.
- v3 used a 16-rule block and did not show the drop. Its pre-registration was committed after the Haiku data, so the history does not prove the order.
- The v3 ablation (one prompt, one seed per rule, a reused baseline) suggested any extra line helps, including the control.
- v4 is a pre-registered replication (plan in commit 3a17c74, data in 53c97aa; one pilot is disclosed in [PREREGISTER](study/v4/PREREGISTER.md)). The control effect did not replicate. The "Noted." effect did.

The p-values are conditional on these prompts, this filler and one CLI version (2.1.325). They do not cover other prompts, files or models.

## What to do with it

- If a small model ignores style rules in your CLAUDE.md, a rule that shapes every reply's opening may carry them. Test it before you rely on it.
- Measure with `rulecheck --compare`. Detecting a change from 45% to 65% at 80% power (two-sided alpha 0.05, normal approximation) needs about 96 runs per rule per file. At 20 runs per rule, a 20-point change is near the edge of detection.

## Hand check

I read 40 random failing answers: 11 were regex false fails (the answer used "theatre" and named "theater" only as a contrast). Applying that rule to all 217 failures (79 flips, found by the rule, not each read) gives base 64%, "Noted." 86% (16 vs 2 cells, p=0.0013), and the same conclusions: the control stays non-significant and its British-only signal goes away; the blank line stays flat. See [HANDCHECK.md](study/v4/HANDCHECK.md).

## Reproduce

```
python3 study/v4/make_variants.py
study/v4/run.sh haiku 4
python3 study/v4/report.py
```

About 480 sessions; needs a logged-in `claude` CLI. Links: [PREREGISTER](study/v4/PREREGISTER.md), results for [v2](study/v2/RESULTS.md) and [v3](study/v3/RESULTS.md), [raw v4 data](study/v4/raw).

## Install

```
curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py
```

Override the CLI with `CLAUDE_BIN`. MIT license.

## Usage

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the final answer and every tool call (both are case-insensitive regexes, both optional). `"files": {"name": "content"}` adds files to a test. `--prefill FILE` sends the file as turn 1 and runs each test as turn 2. Exit code 1 if any test is under `--min` percent. Use `--isolate` so your user-level `~/.claude/CLAUDE.md` is not loaded. It costs `runs` x `tests` sessions per file, double with `--compare`. Tests: `python3 -m unittest discover -s tests`.
