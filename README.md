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

`--json` prints every answer with a UTC timestamp (`t`).

## What I found

v4 said `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%, p<0.0001. That p treated filler seeds as independent. I pre-registered v5 with 20 fresh prompts and it missed: 52% to 61%, p=0.11, with British spelling at ceiling. So I pre-registered v6 before any data ([plan](study/v6/PREREGISTER.md), commit 5ddfd05; data 8687b9d): one rule ("reply in Spanish"), 48 fresh prompts, Haiku (claude-haiku-5-5), Claude Code 2.1.325, 4 conditions x 3 filler seeds x 2 runs = 1152 sessions; 0 errors. The unit is the prompt (exact sign test, ties dropped). `nine` is an unrelated rule: "Keep each function under 50 lines."

| condition | passes | prompts up / down / tied vs base | raw p | Holm p | pooled diff, bootstrap 95% CI (descriptive) |
|---|---|---|---|---|---|
| base | 10/288 = 3% | | | | |
| noted | 38/288 = 13% | 10 / 1 / 37 | 0.0117 | 0.0117 | +9.7 pts [+3.8, +16.3] |
| sure | 51/288 = 18% | 12 / 1 / 35 | 0.0034 | 0.0103 | +14.2 pts [+6.9, +22.6] |
| nine | 25/288 = 9% | 9 / 2 / 37 | 0.0654 | 0.0654 | +5.2 pts [+1.4, +10.1] |
| noted vs sure | | 1 / 9 / 38 | 0.0215 | 0.0430 | -4.5 pts [-8.0, -1.4] |

![Bar chart of v6 Haiku Spanish-rule pass rates by condition: base 3%, noted 13%, sure 18%, nine 9%.](study/v6/v6.svg)

- H1 (primary, noted beats base): met, 10 vs 1 prompts, p=0.0117.
- H2 (sure beats base): met, 12 vs 1, Holm p=0.0103.
- H3 (the unrelated rule does nothing): met as written (p=0.0654, 5.2 points, under 10). It trends up, so some lift may come from any added line.
- H4 (noted and sure do not differ): failed. Sure beat noted, 9 prompts to 1, Holm p=0.043.

Openers were used 286/288 and 282/288 times.

Hand check ([HANDCHECK.md](study/v6/HANDCHECK.md)): 80 answers (40 judge fails, 40 passes), opener stripped, condition hidden, labelled by a separate Claude Sonnet. 76/80 agree. All 4 disagreements are false fails: short correct Spanish answers with under 3 listed function words, 2 in noted and 2 in sure. 0 false passes. The judge is conservative, and its errors work against the openers.

Limits: Haiku only (Sonnet and Opus sat at ceiling in [v3](study/v3/RESULTS.md)); one CLI version and rule type; absolute rates are low (3% to 13-18%).

Should I add an opener to my CLAUDE.md? On Haiku, a reply-shaping opener raised Spanish compliance, and "Sure." more than "Noted.". An unrelated line helped a little (not significant). Test your own file with `rulecheck --compare` on many prompts, since its sign test counts one test as one unit.

## Mistakes I made

- Pseudo-replication: every (filler seed, prompt) pair counted as independent, so p<0.0001 was far too small.
- A regex judge that fails "tyre (tire in US)"; v5's `ignore` cuts the US form near a contrast cue.
- Prompts at the ceiling: v5 was underpowered by British spelling at 54/60.

## Testing your own CLAUDE.md

Count prompts, not runs. A two-sided exact sign test at alpha 0.05 reaches 84% power at 23 non-tied prompts if the opener truly wins 80% of non-tied prompts.

| non-tied prompts | 20 | 21 | 22 | 23 |
|---|---|---|---|---|
| power | 0.804 | 0.769 | 0.733 | 0.840 |

v5 had 10 non-tied of 20. v6 had 11 (H1) and 13 (H2) of 48, so plan for many tied prompts. Script:

```python
from math import comb
p2 = lambda k, n: min(1, 2 * sum(comb(n, i) for i in range(min(k, n-k) + 1)) / 2**n)
power = lambda n, q=0.8: sum(comb(n, k) * q**k * (1-q)**(n-k) for k in range(n + 1) if p2(k, n) < 0.05)
print(power(23))  # 0.84
```


## History and reproduce

[v2](study/v2/RESULTS.md): one prompt, a big drop. [v3](study/v3/RESULTS.md): 16 rules, no drop. [v4](study/v4/RESULTS.md): the 45% to 76% claim, superseded. [v5](study/v5/PREREGISTER.md) (20 prompts, 480 sessions): base 52%, noted 61%, 8 vs 2 prompts, p=0.11, so the primary test missed ([data](study/v5/raw)). v6: [plan](study/v6/PREREGISTER.md), [results](study/v6/RESULTS.md), [raw data](study/v6/raw).

```
python3 study/v6/make_variants.py
study/v6/run.sh haiku 2
python3 study/v6/report.py
```

1152 sessions, about 16 minutes at 6 jobs; needs a logged-in `claude` CLI.

## Install and usage

Single file: `curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py`. Override the CLI with `CLAUDE_BIN`.
```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive regexes, both optional). `"files"` adds files to a test. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. Exit 1 if a test is under `--min` percent. `--isolate` skips your user CLAUDE.md. `--compare` also prints a sign test that treats each test as the unit; runs of one test are not independent evidence, so use many tests. Cost: `runs` x `tests` sessions per file, doubled by `--compare`. Tests: `python3 -m unittest discover -s tests`.

MIT license.
