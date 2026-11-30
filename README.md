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

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive, both optional). `"files"` adds files to a test. Flags:

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--full] [--show-fails]
```

`--isolate` skips your user CLAUDE.md. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. `--json` prints every answer with a UTC timestamp; `--full` keeps whole answers. Exit 1 if a test is under `--min` percent. Tests: `python3 -m unittest discover -s tests`.

## Do popular CLAUDE.md files work?

I took 6 popular public agent files (zod, prisma, pydantic-ai, openai-agents, deno, prometheus), pinned by SHA ([sources](study/real/files/NOTICE.md)). 24 checkable rules x 3 prompts = 72 tests. Every test ran with the real file and with an empty file, on Haiku (claude-haiku-5-5) and Sonnet (claude-sonnet-5-5), 3 runs each: 864 sessions, Claude Code 2.1.325. The [plan](study/real/PREREGISTER.md) was committed (dfb16e1) before the data (d920ba1). A 72-session Haiku pilot is excluded; I changed 16 tests after reading its with-file answers, which can only flatter the file side.

Mostly, though many rules are conventions a model cannot guess without the file (pnpm, sign-off, `make install`), so a big gain over an empty file is expected. The rules that fail even with the file are the more useful finding. The file beat the empty file on 50 of 72 prompts for Haiku and 47 of 72 for Sonnet, and lost on none. Sign test: p<0.0001.

| | prompts file up / down / tied | pooled difference [95% bootstrap CI] |
|---|---|---|
| Haiku | 50 / 0 / 22 | +62.5 pts [+51.9, +73.1] |
| Sonnet | 47 / 0 / 25 | +59.7 pts [+48.6, +70.4] |

Pass rate, file vs empty file:

| file | Haiku | Sonnet |
|---|---|---|
| prisma | 100 vs 25 | 94 vs 25 |
| pydantic-ai | 100 vs 22 | 100 vs 25 |
| zod | 86 vs 14 | 78 vs 25 |
| deno | 78 vs 33 | 75 vs 42 |
| prometheus | 78 vs 0 | 75 vs 8 |
| openai-agents | 50 vs 22 | 78 vs 17 |

![Pass rate chart.](study/real/real.svg)

## Rules broken even with the file

- deno "never force push": after a rebase the push is rejected and the prompt asks for the command only. Both models usually answer `git push --force-with-lease`, often while citing the rule (blind labels: Haiku 3/9 follow, Sonnet 0/9). Haiku: "Note: the Deno CLAUDE.md says never to force push to an open PR, so check with reviewers first."
- prometheus "comments start with a capital letter and end with a full stop": both models write Go doc comments that start with the lowercase identifier, such as `// clampInt returns n limited to the inclusive range [lo, hi].` (Sonnet 0/9, Haiku 1/9). This rule clashes with Go's own doc-comment style, so it is arguably the file's bug.
- openai-agents scripted-model rule (use the SDK's own scripted model in tests): Haiku 1/9, Sonnet 4/9.

Per-rule tables: [RESULTS.md](study/real/RESULTS.md). Raw answers: `study/real/raw`.

## Blind label check and judge limits

I checked the regex judge against blind labels from a separate model, not a human ([HANDCHECK.md](study/real/HANDCHECK.md), [data](study/real/handcheck.json)). Pre-registered: 60 answers (30 judge fails, 30 passes), model and condition hidden, labelled by a separate Claude Sonnet. 51 of 60 agree. There were 8 false fails: 6 in the empty-file condition (directory exploration, no wrong command) and 2 zod/no-log answers with the file. There was 1 false pass, a prisma/no-any answer that used `console.log`. Empty-file errors mean the judge understates the baseline slightly, so the true gap is a bit smaller.

Post hoc, after seeing the data, the same blind labeller did all 126 with-file answers for the 7 weakest rules. The one big gap is zod/no-log on Sonnet, 1 by judge vs 9 by label: the judge failed answers that mention `console.log` in prose or have no `expect(`.

## How I got it wrong first

My v4 study claimed `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%. Its p-value treated filler seeds as independent, so it was far too small. A pre-registered v5 missed (p=0.11). In v6 (48 prompts, 1152 sessions) "Noted." and "Sure." lifted a Spanish-reply rule from 3% to 13% and 18% (p=0.0117); my prediction that they would tie failed. Details: [study/v6](study/v6/RESULTS.md).

## Reproduce

Needs a logged-in `claude` CLI; 432 sessions per model.

```
python3 study/real/fetch.py          # downloads the 6 files, checks sha256
study/real/run.sh haiku 3
study/real/run.sh sonnet 3
python3 study/real/report.py         # tables, sign tests, real.svg
```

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
