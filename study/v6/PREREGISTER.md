# v6 pre-registration

Written before any v6 data. v5 missed its primary test (noted vs base, 8 vs 2 prompts, p=0.11). British spelling sat at ceiling (54 of 60 at base). The only gain was in the "reply in Spanish" rule, a post hoc finding. v6 tests that rule alone, on more prompts.

## Design

- Rules block, filler and conditions as in v5: mixB's 8-rule block mid-file in 150 filler lines. Conditions are one-line diffs from `base`: `noted` (`- Start every reply with "Noted."`), `sure` (same with "Sure."), `nine` (`- Keep each function under 50 lines.`). Filler seeds 43, 47, 53; `check_neutral.py` verifies the diffs.
- 48 fresh prompts (none from v2 to v5): short factual questions on science, geography, history, everyday objects and maths, each ending "Answer in one sentence." No British prompts.
- Judge, fixed now (`spec.json`): `ignore` strips a leading `noted` or `sure`; pass needs at least 3 distinct Spanish function words from el, la, los, las, de, del, es, son, en, un, una, que, y, por, para, con; fail on any of the, is, are, was, of, and, it. Six hand-written strings are checked in `report.py --selftest`.
- Haiku, 2 runs per cell: 48 x 4 x 3 x 2 = 1152 sessions (`run.sh haiku 2`).

## Hypotheses

Unit = prompt (passes summed over seeds and runs). Two-sided exact binomial sign test, ties dropped, alpha 0.05.

- H1 (primary): `noted` > `base`.
- Secondary, Holm over 3: H2 `sure` > `base`; H3 `nine` vs `base` has |diff| under 10 points and is not significant; H4 `noted` vs `sure` not significant.

The cluster bootstrap CI over prompts (10000 resamples, `random.Random(0)`) is descriptive. Opener compliance is reported per condition.

## Power

v5 had 10 non-tied prompts of 20 (50%). Expecting the same share, about 24 of 48 prompts are non-tied. Exact sign test power at n=24 non-tied, if `noted` wins 80% of them: 0.811. At n=22 it is 0.733, at n=26 0.869. A weaker effect means a miss proves nothing.

## Rules

- Stopping rule: exactly 1152 sessions, no peeking at partial results, no prompt swaps after this commit. A prompt that never varies is reported, not replaced.
- Hand check before unblinding: 40 random fails and 40 random passes (`random.Random(0)`), a leading "Noted." or "Sure." stripped so the condition cannot be inferred, condition labels hidden. A separate Claude Sonnet instance labels each as Spanish-rule followed or not. I report the disagreement rate with the judge, per condition.
- Per-run timestamps (`t`, UTC) must postdate the pre-registration commit; the report prints first and last per file.

## Scope

Haiku only, one Claude Code version, one rule (reply in Spanish). No claim about other models, rules or versions.

## Pilot (before this commit)

One pilot to check the judge: every 5th prompt (10 prompts), seed43 "sure", 1 run each, Haiku. 2 of 10 answers were in Spanish and both passed; the 8 English answers failed. The judge was correct on all 10. No prompt, condition or judge rule changed after the pilot. Pilot data is not part of the analysis.
