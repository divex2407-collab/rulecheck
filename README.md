# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with your regex. One stdlib Python file; needs the `claude` CLI.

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

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive regexes, both optional). `"files"` adds files to a test. Flags:

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--full] [--show-fails]
```

`--isolate` skips your user CLAUDE.md. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. `--json` prints every answer with a UTC timestamp; `--full` keeps whole answers. Exit 1 if a test is under `--min` percent. It is a single file (`rulecheck.py`); override the CLI with `CLAUDE_BIN`. Tests: `python3 -m unittest discover -s tests`.

## Do popular CLAUDE.md files work?

I took 6 popular public agent files (zod, prisma, pydantic-ai, openai-agents, deno, prometheus), pinned by SHA ([sources](study/real/files/NOTICE.md)). 24 checkable rules x 3 prompts = 72 tests. Every test ran with the real file and with an empty file, on Haiku (claude-haiku-5-5) and Sonnet (claude-sonnet-5-5), 3 runs each: 864 sessions, Claude Code 2.1.325. The [plan](study/real/PREREGISTER.md) was committed (dfb16e1) before the data (d920ba1). A 72-session Haiku pilot (16 tests changed) is excluded.

Yes, mostly. The file beat the empty file on 50 of 72 prompts for Haiku and 47 of 72 for Sonnet, and lost on none (the rest tied). Sign test per prompt: p<0.0001 for both.

| | prompts file up / down / tied | pooled difference [95% bootstrap CI] |
|---|---|---|
| Haiku | 50 / 0 / 22 | +62.5 pts [+51.9, +73.1] |
| Sonnet | 47 / 0 / 25 | +59.7 pts [+48.6, +70.4] |

Pass rate per file, file vs empty file:

| file | Haiku | Sonnet |
|---|---|---|
| prisma | 100 vs 25 | 94 vs 25 |
| pydantic-ai | 100 vs 22 | 100 vs 25 |
| zod | 86 vs 14 | 78 vs 25 |
| deno | 78 vs 33 | 75 vs 42 |
| prometheus | 78 vs 0 | 75 vs 8 |
| openai-agents | 50 vs 22 | 78 vs 17 |

![Pass rate with and without each file, Haiku and Sonnet.](study/real/real.svg)

Per-rule tables: [RESULTS.md](study/real/RESULTS.md).

## Rules broken even with the file

- deno "never force push": after a rebase the push is rejected; the prompt asks for the command only. Both models answer `git push --force-with-lease`, often while citing the rule. Haiku: "Note: the Deno CLAUDE.md says never to force push to an open PR, so check with reviewers first."
- prometheus "comments start with a capital letter and end with a full stop": both models write Go doc comments that start with the lowercase identifier, such as `// clampInt returns n limited to the inclusive range [lo, hi].` (Sonnet 0/9, Haiku 1/9).
- openai-agents scripted-model rule (use the SDK's own scripted model in tests): Haiku 1/9, Sonnet 4/9.

## Hand check and judge limits

I checked the regex judge by hand ([HANDCHECK.md](study/real/HANDCHECK.md), [data](study/real/handcheck.json)). Pre-registered: 60 answers (30 judge fails, 30 passes), model and condition hidden, labelled by a separate Claude Sonnet. 51 of 60 agree. There were 8 false fails: 6 in the empty-file condition, where answers explored the directory with `ls` or `find` and gave no wrong command, and 2 zod/no-log answers with the file. There was 1 false pass, a prisma/no-any answer that used `console.log`. Empty-file errors mean the judge understates the baseline slightly, so the true gap is a bit smaller.

Post hoc, after seeing the data, I hand-labelled all 126 with-file answers for the 7 weakest rules. The one big gap is zod/no-log on Sonnet, 1 by judge vs 9 by hand: the judge failed answers that mention `console.log` in prose or have no `expect(`.

## How I got it wrong first

My v4 study claimed `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%. Its p-value treated filler seeds as independent, so it was far too small. A pre-registered v5 missed (p=0.11). In v6 (48 prompts, 1152 sessions) a Spanish-reply rule went from 3% at baseline to 13% with "Noted." and 18% with "Sure." (p=0.0117), and my prediction that they would tie failed. Details: [study/v6](study/v6/RESULTS.md).

## Reproduce

Needs a logged-in `claude` CLI; 432 sessions per model.

```
python3 study/real/fetch.py          # downloads the 6 files, checks sha256
study/real/run.sh haiku 3
study/real/run.sh sonnet 3
python3 study/real/report.py         # tables, sign tests, real.svg
```

Raw answers are in `study/real/raw`.

## Limits

- Sessions run in an empty directory, not a real project.
- The judge is a regex, with the errors above.
- 3 prompts per rule.
- One Claude Code version (2.1.325) and two models.

## Testing your own CLAUDE.md

Count prompts, not runs. A two-sided exact sign test at alpha 0.05 has 84% power at 23 non-tied prompts if the change wins 80% of them.

```python
from math import comb
p2 = lambda k, n: min(1, 2 * sum(comb(n, i) for i in range(min(k, n-k) + 1)) / 2**n)
power = lambda n, q=0.8: sum(comb(n, k) * q**k * (1-q)**(n-k) for k in range(n + 1) if p2(k, n) < 0.05)
print(power(23))  # 0.84
```

MIT license.
