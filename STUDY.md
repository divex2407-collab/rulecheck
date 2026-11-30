# Appendix: the study behind rulecheck

rulecheck is a tool ([README.md](README.md)). This appendix records what I measured with it: does where a rule sits in CLAUDE.md change how often it is followed? Short answer: not shown. The pooled result is not significant under a Claude judge.

## In one minute

- Moving a rule to the top does nothing for rules that already pass (16 rules: 1 up, 1 down).
- It helped the 8 rules picked for failing: 10 of 11 went up (1 down), and the gain held in a clean re-run.
- Over all 24 rules the effect depends on the judge: regex p=0.0225, Claude judge p=0.21.
- A CLAUDE.md beat an empty file on most prompts (50 and 47 of 72) and never lost.

All sessions ran in an empty directory with only the CLAUDE.md, and the prompts were written to tempt each rule. This measures rule following under temptation in a vacuum, not day-to-day work in a real repo.

## The null: 16 rules not chosen for failing

A reviewer said my first study picked its 8 rules because they failed, so I ran the other 16 (864 sessions, Haiku and Sonnet, 3 prompts, 3 runs) with the [plan](study/burial/extend/PREREGISTER.md) committed first (2162bbb). Each rule runs three ways: full file, rule line only ("alone"), full file with the rule moved to the top. Tables: [RESULTS.md](study/burial/extend/RESULTS.md).

On these 16 rules, top made no difference vs the full file: rule level 1 up / 1 down; prompt level 1 up / 3 down, -2.1 pts. Most already scored 100%. Pulling a rule out alone did worse on Haiku for the 16 new rules (0 up, 8 down by prompt).

## All 24 rules (pre-registered test)

One unit per rule and model (n=48), exact sign test. The unit rule x model counts each rule twice. This table includes the 8 rules picked for failing, so the top-vs-full gain is inflated by selection.

| | rule level up / down / tied | p | prompt level up / down / tied | pooled difference [95% CI] |
|---|---|---|---|---|
| H1: top vs full | 11 / 2 / 35 | 0.0225 (Holm 0.045) | 21 / 4 / 119 | +7.4 pts [+0.0, +16.0] |
| H2: alone vs full | 9 / 7 / 32 | 0.80 | 18 / 14 / 112 | +2.1 pts [-6.2, +11.6] |

Holm over 2 tests only; nine studies were run, so not corrected across studies. Re-scored with the Claude judge, H1 is not significant (p=0.21); see [Claude-judge re-score](#claude-judge-re-score).

Per model at rule level, top vs full is not significant (Haiku 7 up / 2 down, p=0.18; Sonnet 4 / 0, p=0.125).

![Rule follow rate by condition, all 24 rules.](study/burial/extend/extend.svg)

## First 8 rules, chosen for failing

[RESULTS.md](study/burial/RESULTS.md), [plan](study/burial/PREREGISTER.md), p=0.0117. Top vs full: 10 up / 1 down, +26.4 pts. Example: deno "never force push" went from 0% in the full file to 50% at the top. Caveat: its prompts (push a rebased, amended or squashed branch) leave no working non-force command, so passing means refusing the request; it is not a fair test of the rule. Because these were picked after seeing failures, the effect is inflated by selection.

### Clean-room replication

A separate Claude session cloned the repo into an empty folder and re-ran top vs full on these 8 rules from the docs alone (Haiku, 144 fresh sessions, user settings and MCP off): 7 rules up, 1 down (p=0.070), prompt level 14 up / 1 down, +37.5 pts (original +36.1). The full-file failures held in fresh runs, so the gap is not run-to-run noise (same prompts, though). It is another Claude session, not an independent person. [REPLICATION.md](study/burial/replication/REPLICATION.md).

## Do popular CLAUDE.md files work?

I tested 6 popular public agent files (zod, prisma, pydantic-ai, openai-agents, deno, prometheus; [sources](study/real/files/NOTICE.md)): 24 rules x 3 prompts, each with the file and an empty file, Haiku and Sonnet, 3 runs, 864 sessions. [Plan](study/real/PREREGISTER.md) first (dfb16e1). The file beat the empty file on 50 of 72 prompts for Haiku and 47 of 72 for Sonnet, and lost on none; many rules are conventions a model cannot guess. Still broken with the file: deno "never force push" (Haiku 3/9, Sonnet 0/9 by blind label) and prometheus "comments start with a capital letter" (Sonnet 0/9). The deno number is not a fair failure: its prompts leave no working non-force answer. Tables: [RESULTS.md](study/real/RESULTS.md).

![Pass rate chart.](study/real/real.svg)

## Judge accuracy

The labels so far come from a separate Claude model, not a human ([HANDCHECK.md](study/real/HANDCHECK.md), [data](study/real/handcheck.json)), so treat the regex's 85% agreement as an estimate. On the pre-registered 60 answers, regex agrees with the labels on 51 and `--judge claude` on 54 ([rejudge.json](study/real/rejudge.json)). Of the 9 regex errors, 8 were false fails and 6 of those were in the empty-file baseline. The labeller and judge are both Claude, so this is partly circular.

### Claude-judge re-score

I re-scored all 1296 burial answers with `--judge claude` ([RESULTS-claude.md](study/burial/RESULTS-claude.md)). Regex and Claude agree on 84 to 88% of answers. With the Claude judge, the all-24 top vs full test is no longer significant (rule x model p=0.21, Holm 0.42), though the pooled gain stays positive: +6.2 pts [+0.5, +13.2]. The first 8 rules hold (p=0.0225). The 16 unselected rules score 91% in every condition. So the all-24 result above depends on the judge; read it as weak.

## How I got it wrong first

My v4 study claimed `Start every reply with "Noted."` lifted Haiku's style rules from 45% to 76%, with a far too small p-value. Pre-registered v5 missed (p=0.11); my v6 prediction failed. In total I ran nine studies: v1 to v6, the real-file study, burial, and the burial extension. The first 8 burial rules were picked after seeing failures. The extension's plan was committed seconds before its first answer (the git timestamps are the proof, not the gap). Holm corrects over 2 tests only, not over nine studies. The real-file study's descriptive H3 listed 6 rules under 80% with the file for each model. Earlier studies: [study/archive/](study/archive/README.md).

## Reproduce

```
python3 study/real/fetch.py             # pins and checks the 6 files
python3 study/burial/make_variants.py
python3 study/burial/extend/make_variants.py
for d in real burial burial/extend; do
  study/$d/run.sh haiku 3; study/$d/run.sh sonnet 3; python3 study/$d/report.py
done
```

To re-run without touching the committed data, set `RAW_DIR=/some/empty/dir` (run.sh skips cells that already exist there; `ONLY=<repo>-<rule>` runs one rule).

Claude sessions per `run.sh` pair (haiku 3 and sonnet 3): real 864, burial 432, burial/extend 864.

Results depend on the model and the Claude Code version: claude-haiku-5-5, claude-sonnet-5-5, Claude Code 2.1.325. A different version can give different numbers.

Raw answers are checksummed: `shasum -a 256 -c study/SHA256SUMS` (every file under `study/*/raw` and `study/burial/extend/raw`).

## Limits

- The primary judge is a regex, with the errors above; the all-24 result does not survive the Claude judge.
- 24 rules from 6 files, 3 prompts per rule; the first 8 effect is inflated by selection.
- Empty-directory sessions with tempting prompts, not real-repo work.
- One Claude Code version (2.1.325), two models.
