# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with a regex you write. One Python file, stdlib only. Needs the `claude` CLI.

```
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck spec.json --claude-md CLAUDE.md --isolate
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # Wilson intervals, Fisher p
```

`spec.json` holds 2 to 5 tests; `ignore` cuts a phrase the prompt echoes:

```json
{"model": "haiku", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

`--json` prints every answer with a UTC timestamp (`t`), so you can show the data postdates your plan.

## What I found when I tried to replicate my own result

v4 said `Start every reply with "Noted."` lifted Haiku's two style rules (British spelling, reply in Spanish) from 45% to 76%, cell-level p<0.0001. A reviewer noted my filler seeds are not independent. Per prompt it is 9 up and 1 down, p=0.02. With a contrast-aware judge, added after I saw the data, 6 vs 1, p=0.125.

So I pre-registered v5 (commit b0c3276): 20 fresh prompts, 4 conditions, the prompt as the unit, the contrast-aware judge fixed in advance. Data is commit 55efb05; every run timestamp is after the plan. Haiku, Claude Code 2.1.325, 3 seeds, 2 runs each: 480 sessions. "Noted." and "Sure." are openers; "Keep each function under 50 lines." is the unrelated rule.

| condition | pooled | british | spanish | prompts up / down vs base | p | pooled diff, bootstrap 95% CI |
|---|---|---|---|---|---|---|
| base | 62/120 = 52% | 54/60 | 8/60 | | | |
| noted | 73/120 = 61% | 56/60 | 17/60 | 8 / 2 | 0.11 | +9.2 pts [-0.8, +20.8] |
| sure | 79/120 = 66% | 57/60 | 22/60 | 7 / 2 | 0.54 (Holm) | +14.2 pts [+3.3, +27.5] |
| nine (unrelated rule) | 60/120 = 50% | 50/60 | 10/60 | 3 / 6 | 0.91 (Holm) | -1.7 pts [-8.3, +5.8] |

![Bar chart of v5 Haiku pass rates by condition: base 52%, noted 61%, sure 66%, nine 50%.](study/v5/v5.svg)

*Pooled pass rate, 120 answers per bar. The test unit is the prompt.*

The pre-registered primary test (noted vs base) missed: 8 vs 2, p=0.11, so H1 is not met. The unrelated rule did nothing (H3 met). "Sure." did about as well as "Noted.". Opener compliance: 119/120 ("Noted.") and 113/120 ("Sure.").

The gain is in Spanish: 8 of 60 base, 17 "Noted.", 22 "Sure.". British spelling was already 54 of 60 at base, too near the ceiling to show anything.

A separate reviewer, condition hidden, read 40 random failing answers. 2 were false fails (one base, one nine), so the judge is sound and its errors do not favour the openers ([HANDCHECK.md](study/v5/HANDCHECK.md)).

Conclusion: an opening rule tended to help Haiku follow the hard rule (reply in Spanish), but the pre-registered test missed p<0.05. Sonnet and Opus were at ceiling in [v3](study/v3/RESULTS.md) (39/40 and 40/40). Limits: Haiku only, 20 prompts, one CLI version.

## Mistakes I made, so you can skip them

- Pseudo-replication. I counted every (filler seed, prompt) pair as independent. Seeds change filler, not the question, so p<0.0001 was far too small.
- A regex judge that fails "tyre (tire in US)". v5's `ignore` pattern cuts the US form near a contrast cue.
- A pre-registration with no timestamps. Now every answer carries a UTC time.
- Prompts at the ceiling. British spelling passed 54 of 60 at baseline, leaving no room for a gain.

## Testing your own CLAUDE.md

Count prompts, not runs. A two-sided exact sign test at alpha 0.05 needs 23 non-tied prompts for 80% power (84%) if the opener truly wins 80% of non-tied prompts. 20 reaches 80.4% only by discreteness; 21 and 22 fall below. v5 had 10 non-tied of 20 prompts, so plan on about twice that many prompts. Script:

```python
from math import comb
def p2(k, n):  # two-sided exact sign test
    return min(1, 2 * sum(comb(n, i) for i in range(min(k, n - k) + 1)) / 2**n)
def power(n, q=0.8):
    return sum(comb(n, k) * q**k * (1-q)**(n-k) for k in range(n + 1) if p2(k, n) < 0.05)
print(power(23))  # 0.84
```

Avoid prompts where the baseline is near 100%.

## History and reproduce

- [v2](study/v2/RESULTS.md): one prompt, a big drop.
- [v3](study/v3/RESULTS.md): 16 rules, no drop.
- [v4](study/v4/RESULTS.md): the 45% to 76% claim, since corrected (v4 numbers are superseded).
- v5: [pre-registration](study/v5/PREREGISTER.md), [raw data](study/v5/raw).

```
python3 study/v5/make_variants.py
study/v5/run.sh haiku 2
python3 study/v5/report.py
```

480 sessions, about 7 minutes at run.sh's 6 jobs; needs a logged-in `claude` CLI.

## Install and usage

```
curl -O https://raw.githubusercontent.com/divex2407-collab/rulecheck/main/rulecheck.py
```

Override the CLI with `CLAUDE_BIN`.
```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--show-fails]
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call (case-insensitive regexes, both optional). `"files"` adds files to a test. `--prefill FILE` sends the file as turn 1 and runs each test as turn 2. Exit 1 if a test is under `--min` percent. `--isolate` skips your user-level CLAUDE.md. Cost: `runs` x `tests` sessions per file, double with `--compare`. Tests: `python3 -m unittest discover -s tests`.

MIT license.
