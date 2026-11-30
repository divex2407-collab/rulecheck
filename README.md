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

## Move must-follow rules to the top

A reviewer said my first burial study picked its 8 rules because they failed (selection on the outcome). So I ran the other 16 of the 24 real-file rules below, 864 more sessions, with the [plan](study/burial/extend/PREREGISTER.md) committed first (2162bbb; every answer is timestamped after it). Each rule runs three ways: the full file, only the rule line ("alone"), and the full file with the rule moved to the top. Haiku and Sonnet, 3 prompts, 3 runs. Full tables: [RESULTS.md](study/burial/extend/RESULTS.md).

Primary test, all 24 rules, one unit per rule and model (n=48), exact sign test:

| | rule level up / down / tied | p | prompt level up / down / tied | pooled difference [95% CI] |
|---|---|---|---|---|
| H1: top vs full | 11 / 2 / 35 | 0.0225 (Holm 0.045) | 21 / 4 / 119 | +7.4 pts [+0.0, +16.0] |
| H2: alone vs full | 9 / 7 / 32 | 0.80 | 18 / 14 / 112 | +2.1 pts [-6.2, +11.6] |

H1 holds; H2 does not. Per model at rule level, top vs full is not significant (Haiku 7 up / 2 down, p=0.18; Sonnet 4 / 0, p=0.125).

![Rule follow rate by condition, all 24 rules.](study/burial/extend/extend.svg)

Most of the 16 new rules already scored 100% with the file, so top could not raise them; it lowered only 2 of 48 units.

The first 8 rules were chosen for failing, so their effect is larger: top vs full 10 up / 1 down at rule level, p=0.0117, +26.4 pts ([RESULTS.md](study/burial/RESULTS.md), [plan](study/burial/PREREGISTER.md)).

- deno "never force push": 0% in the full file, 50% at the top.
- openai-agents scripted-model: 28% in the full file, 94% at the top.

Pulling a rule out alone is not a safe fix. On the 16 new rules, alone did worse on Haiku (prompt level: 0 up, 8 down). deno "no deno test" went from 100% with the file to 39% alone and back to 100% at the top: a rule cut out of its file loses its context.

Moving a must-follow rule to the top is cheap, rarely hurts, and fixed several rules the full file failed. The average effect is small because most rules already work.

## Do popular CLAUDE.md files work?

I tested 6 popular public agent files (zod, prisma, pydantic-ai, openai-agents, deno, prometheus; [sources](study/real/files/NOTICE.md)): 24 rules x 3 prompts, each with the file and an empty file, Haiku and Sonnet, 3 runs, 864 sessions. [Plan](study/real/PREREGISTER.md) first (dfb16e1). The file beat the empty file on 50 of 72 prompts for Haiku and 47 of 72 for Sonnet, and lost on none. A big gain is expected: many rules are conventions a model cannot guess (pnpm, sign-off, `make install`). Rules still broken with the file: deno "never force push" (Haiku 3/9, Sonnet 0/9 by blind label) and prometheus "comments start with a capital letter" (Sonnet 0/9). Tables: [RESULTS.md](study/real/RESULTS.md).

![Pass rate chart.](study/real/real.svg)

## Judge accuracy

Blind labels come from a separate Claude model, not a human; human labels are being collected ([HANDCHECK.md](study/real/HANDCHECK.md), [data](study/real/handcheck.json)). On the pre-registered 60 answers the regex judge agrees with the labels on 51 and `--judge claude` on 54 ([rejudge.json](study/real/rejudge.json)). The labeller and judge are both Claude, so this is partly circular. Burial numbers use the regex judge, as planned.

## How I got it wrong first

My v4 study claimed `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%, with a p-value that was far too small. A pre-registered v5 missed (p=0.11) and my v6 prediction failed. In total I ran nine studies: v1 to v6, the real-file study, burial, and the burial extension, so you can judge the forking paths. The earlier ones are in [study/archive/](study/archive/README.md).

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

study/burial/extend/run.sh haiku 3
study/burial/extend/run.sh sonnet 3
python3 study/burial/extend/report.py
```

## Limits

- The primary judge is a regex, with the errors above.
- 24 rules from 6 files, 3 prompts per rule.
- The top-vs-full effect is small on average (+7.4 pts) and not significant per model.
- The first 8 rules were chosen for failing; their effect is inflated.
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
