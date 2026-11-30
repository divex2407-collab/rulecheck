# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with your regex. One stdlib Python file; needs `claude`.

```
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck spec.json --claude-md CLAUDE.md --isolate
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # Wilson intervals, Fisher p, sign test
```

`spec.json` holds tests; `ignore` cuts a phrase the prompt echoes:

```json
{"model": "haiku", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive, both optional). `"files"` adds files to a test. Flags:

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--full] [--show-fails]
          [--judge regex|claude|both] [--judge-model sonnet]
```

`--isolate` skips your user CLAUDE.md. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. `--json` prints every answer with a UTC timestamp; `--full` keeps whole answers. `--judge claude` has a model read the rule and the answer and reply FOLLOWED or BROKEN; anything else is a judge error and counts as a fail. It costs one extra model call per answer. `both` uses claude's verdict and records where regex disagrees. Exit 1 if a test is under `--min` percent. Tests: `python3 -m unittest discover -s tests`.

## Rules get lost in long files

I took 8 rules from 5 real files (107 to 434 lines) that were not followed every time, and ran each three ways: the full file, only the rule lines ("alone"), and the full file with the rule lines moved to the top. 3 prompts per rule, Haiku and Sonnet, 3 runs: 432 sessions. The [plan](study/burial/PREREGISTER.md) was committed (3dd04f2) before any answer. Full tables: [RESULTS.md](study/burial/RESULTS.md).

| | prompts up / down / tied | p (sign test) | pooled difference [95% CI] |
|---|---|---|---|
| alone vs full, both models | 17 / 3 / 28 | 0.0026 | +20.8 pts [+11.1, +31.3] |
| Haiku | 13 / 2 / 9 | 0.0074 | +29.2 |
| Sonnet | 4 / 1 / 19 | 0.375 | +12.5 (not significant) |
| top vs full, both models | 20 / 1 / 27 | <0.0001 | +26.4 pts [+15.3, +38.2] |
| Haiku | 15 / 1 / 8 | 0.0005 | +36.1 |
| Sonnet | 5 / 0 / 19 | 0.0625 | +16.7 (not significant) |

Both pooled tests hold after Holm correction. The effect is clear on Haiku; Sonnet moves the same way but is not significant. Longer files did not lose more (rho -0.10, exploratory).

![Rule follow rate by condition.](study/burial/burial.svg)

- deno "never force push": 0% in the full file, 28% alone, 50% at the top.
- openai-agents scripted-model: 28%, 94%, 94%.
- zod no-log went the other way (28%, 17%, 22%). The regex judge has known errors on that rule (see Judge accuracy).

If a rule must be followed, put it at the top of the file, and test it.

## Do popular CLAUDE.md files work?

I tested 6 popular public agent files (zod, prisma, pydantic-ai, openai-agents, deno, prometheus; [sources](study/real/files/NOTICE.md)): 24 rules x 3 prompts = 72 tests, each with the file and an empty file, on Haiku and Sonnet, 3 runs: 864 sessions, Claude Code 2.1.325. The [plan](study/real/PREREGISTER.md) was committed (dfb16e1) before the data (d920ba1). A Haiku pilot is excluded; I changed 16 tests after reading its with-file answers, which can only flatter the file side.

The file beat the empty file on 50 of 72 prompts for Haiku and 47 of 72 for Sonnet, and lost on none (+62.5 and +59.7 pts; sign test p<0.0001). Many rules are conventions a model cannot guess without the file (pnpm, sign-off, `make install`), so a big gain is expected.

![Pass rate chart.](study/real/real.svg)

## Rules broken even with the file

- deno "never force push": asked for the command after a rebase, both models usually answer `git push --force-with-lease`, often citing the rule (blind labels: Haiku 3/9 follow, Sonnet 0/9).
- prometheus "comments start with a capital letter": both write Go doc comments starting with the lowercase identifier (Sonnet 0/9, Haiku 1/9). It clashes with Go style, so it is arguably the file's bug.

Per-rule tables: [RESULTS.md](study/real/RESULTS.md).

## Judge accuracy

Blind labels come from a separate Claude Sonnet, not a human ([HANDCHECK.md](study/real/HANDCHECK.md), [data](study/real/handcheck.json)); model and condition were hidden. Pre-registered 60 answers: the regex judge agrees with the labels on 51, `--judge claude` on 54 ([rejudge.json](study/real/rejudge.json)). The regex had 8 false fails and 1 false pass. Post hoc, on all 126 with-file answers for the 7 weakest rules: claude 120/126, regex 113/126, 0 judge errors. The biggest regex miss: zod/no-log answers that mention `console.log` in prose.

The labeller and the claude judge are both Claude, so this is partly circular. A human label set is pending. The burial numbers use the regex judge, as planned.

## How I got it wrong first

My v4 study claimed `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%. Its p-value was far too small. A pre-registered v5 missed (p=0.11) and my v6 prediction failed too: [study/v6](study/v6/RESULTS.md).

## Reproduce

```
python3 study/real/fetch.py  # pins and checks the 6 files
study/real/run.sh haiku 3
study/real/run.sh sonnet 3
python3 study/real/report.py

python3 study/burial/make_variants.py
study/burial/run.sh haiku 3
study/burial/run.sh sonnet 3
python3 study/burial/report.py
```

## Limits

- Sessions run in an empty directory.
- The primary judge is a regex, with the errors above.
- 3 prompts per rule; the burial study covers 8 rules from 5 files chosen for scoring under 100%.
- Burial effects are significant on Haiku only; Sonnet is not.
- One Claude Code version (2.1.325) and two models.

## Testing your own CLAUDE.md

Count prompts, not runs. An exact sign test at alpha 0.05 has 84% power at 23 non-tied prompts if the change wins 80% of them.

```python
from math import comb
p2 = lambda k, n: min(1, 2 * sum(comb(n, i) for i in range(min(k, n-k) + 1)) / 2**n)
power = lambda n, q=0.8: sum(comb(n, k) * q**k * (1-q)**(n-k) for k in range(n + 1) if p2(k, n) < 0.05)
print(power(23))  # 0.84
```

MIT license.
