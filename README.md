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

## What I found when I tried to replicate my own result

v4 said `Start every reply with "Noted."` lifted Haiku's two style rules (British spelling, reply in Spanish) from 45% to 76%, cell-level p<0.0001. My filler seeds are not independent. Per prompt: 9 up, 1 down, p=0.02; with a contrast-aware judge added after I saw the data, 6 vs 1, p=0.125.

So I pre-registered v5 (commit b0c3276): 20 fresh prompts, 4 conditions, the prompt as unit, the judge fixed in advance. Data is commit 55efb05, every timestamp after the plan. Haiku, Claude Code 2.1.325, 3 seeds x 2 runs: 480 sessions. "Noted." and "Sure." are openers; "Keep each function under 50 lines." is the unrelated rule (nine).

| condition | pooled | british | spanish | prompts up / down vs base | raw p | Holm p | pooled diff, bootstrap 95% CI |
|---|---|---|---|---|---|---|---|
| base | 62/120 = 52% | 54/60 | 8/60 | | | | |
| noted | 73/120 = 61% | 56/60 | 17/60 | 8 / 2 | 0.11 | none | +9.2 pts [-0.8, +20.8] |
| sure | 79/120 = 66% | 57/60 | 22/60 | 7 / 2 | 0.18 | 0.54 | +14.2 pts [+3.3, +27.5] |
| nine (unrelated rule) | 60/120 = 50% | 50/60 | 10/60 | 3 / 6 | 0.51 | 0.91 | -1.7 pts [-8.3, +5.8] |

![Bar chart of v5 Haiku pass rates by condition: base 52%, noted 61%, sure 66%, nine 50%.](study/v5/v5.svg)

H1 (noted beats base) was not met: 8 vs 2, p=0.11. H2 (sure beats base) was not met: Holm p=0.54. H3 (the unrelated rule does nothing) was met. H4 (noted vs sure not significant) held only because nothing was: p=0.45, 13 of 20 prompts tied. The pooled bootstrap CI treats a prompt's runs as exchangeable, so it is descriptive and weaker than the prompt-level test. Openers were used 119/120 ("Noted.") and 113/120 ("Sure.") times.

The gain is in Spanish (post hoc): 8 of 60 base, 17 "Noted.", 22 "Sure.". British spelling was at ceiling (54 of 60 at base).

Hand check: a separate Claude Sonnet instance labelled 40 random failing answers, condition labels stripped. An opening "Noted." or "Sure." could still reveal the condition, and only fails were sampled. 2 were false fails, one base and one nine ([HANDCHECK.md](study/v5/HANDCHECK.md)).

Conclusion: an opener may help Haiku reply in Spanish, but the pre-registered test missed p<0.05. Sonnet and Opus: ceiling in [v3](study/v3/RESULTS.md). Limits: Haiku, 20 prompts, one CLI version.

**v6 is pre-registered and running:** 48 fresh Spanish-rule prompts, 1152 sessions ([plan](study/v6/PREREGISTER.md)).

Should I add "Noted." to my CLAUDE.md? Not shown to help yet; test yours with `rulecheck --compare` and many prompts.

## Mistakes I made

- Pseudo-replication: every (filler seed, prompt) pair counted as independent, so p<0.0001 was far too small.
- A regex judge that fails "tyre (tire in US)"; v5's `ignore` cuts the US form near a contrast cue.
- Prompts at the ceiling.

## Testing your own CLAUDE.md

Count prompts, not runs. A two-sided exact sign test at alpha 0.05 needs 23 non-tied prompts for 80% power (84%) if the opener truly wins 80% of non-tied prompts.

| non-tied prompts | 20 | 21 | 22 | 23 |
|---|---|---|---|---|
| power | 0.804 | 0.769 | 0.733 | 0.840 |

v5 had 10 non-tied of 20. Script:

```python
from math import comb
p2 = lambda k, n: min(1, 2 * sum(comb(n, i) for i in range(min(k, n-k) + 1)) / 2**n)
power = lambda n, q=0.8: sum(comb(n, k) * q**k * (1-q)**(n-k) for k in range(n + 1) if p2(k, n) < 0.05)
print(power(23))  # 0.84
```


## History and reproduce

[v2](study/v2/RESULTS.md): one prompt, a big drop. [v3](study/v3/RESULTS.md): 16 rules, no drop. [v4](study/v4/RESULTS.md): the 45% to 76% claim, superseded. v5: [plan](study/v5/PREREGISTER.md), [raw data](study/v5/raw).

```
python3 study/v5/make_variants.py
study/v5/run.sh haiku 2
python3 study/v5/report.py
```

480 sessions, about 7 minutes at 6 jobs; needs a logged-in `claude` CLI.

## Install and usage

Single file: `curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py`. Override the CLI with `CLAUDE_BIN`.
```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive regexes, both optional). `"files"` adds files to a test. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. Exit 1 if a test is under `--min` percent. `--isolate` skips your user CLAUDE.md. `--compare` also prints a sign test that treats each test as the unit; runs of one test are not independent evidence, so use many tests. Cost: `runs` x `tests` sessions per file, doubled by `--compare`. Tests: `python3 -m unittest discover -s tests`.

MIT license.
