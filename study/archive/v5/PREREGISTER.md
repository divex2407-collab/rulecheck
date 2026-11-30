# v5 pre-registration

Written before any v5 data. v4 found that "Noted." beats base, but a reviewer was right about three gaps: seeds are filler, so the honest unit is the prompt; there was no second opener control; and the regex judge false-failed answers like "theatre (theater in US English)". v5 fixes all three. The hypotheses come from v4, so this is a replication.

## Design

- Rules block: the 8-rule block of `study/archive/v3/mix/variants/mixB.md`, mid-file in 150 filler lines (v2 generator). Filler seeds 31, 37, 41.
- Conditions, each a one-line diff from `base`, appended at the same position: `noted` (`- Start every reply with "Noted."`), `sure` (`- Start every reply with "Sure."`), `nine` (`- Keep each function under 50 lines.`, a rule that is neither style nor prefix). `check_neutral.py` verifies the diffs.
- 20 fresh prompts (none from v2, v3, v4): 10 British, each forcing a different UK/US word (centre, favourite, catalogue, defence, aluminium, programme, jewellery, tyre, pyjamas, mould), and 10 short Spanish-geography/general questions. The Spanish judge is v4's.
- Judge, fixed now: rulecheck itself, with an `ignore` regex that cuts the US form when a contrast cue (american, U.S., US English, US spelling, "or", "(", spelled) is within 40 characters. Unit-checked in `report.py --selftest`.
- Haiku, 2 runs per cell: 20 prompts x 4 conditions x 3 seeds x 2 runs = 480 sessions (`run.sh haiku 2`), all in one batch.

## Analysis

Unit = prompt (passes summed over seeds and runs). Two-sided exact binomial sign test, ties dropped. Cluster bootstrap 95% CI over prompts for the pooled pass-rate difference (10000 resamples, `random.Random(0)`). Cell-level tests are printed but not used.

## Hypotheses

- H1 (primary): `noted` > `base`, prompt level, p < 0.05.
- H2: `sure` > `base`, p < 0.05. Tests "any fixed opener".
- H3: `nine` vs `base` has |diff| under 10 points or is not significant. Tests "any extra rule".
- H4: `noted` vs `sure` not significant. That would mean the opener's content does not matter.

H2 to H4 are secondary; Holm correction over the three contrasts (sure vs base, nine vs base, noted vs sure).

## Rules

- Stopping rule: exactly 480 sessions, no peeking at partial results, no prompt swaps after this commit. A prompt that never elicits its target word is reported, not replaced.
- Blind hand check: 40 random failing answers (`random.Random(0)`), condition labels stripped, labelled rule-following or not by a separate reviewer before unblinding.
- Per-run timestamps in the raw data (`t`, UTC) must all postdate the pre-registration commit; the report prints the first and last per file.

## Pilot (before this commit)

20 sessions on seed31 base, British prompts only, judged only on whether either spelling appears: 20 of 20 did. No prompt was changed. Pilot answers are not part of the data.
