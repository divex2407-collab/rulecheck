# v4 pre-registration

Written before any v4 data. **This is a replication.** The hypotheses come from v3 data (ablate and mix), so they are not an independent discovery.

## Why v4 exists

The v3 ablation used one prompt and one filler seed per rule, reused a single baseline, and judged with a regex that had a prompt-echo flaw ("theme color" in the prompt could be echoed and fail a British-spelling answer).

## Design

- Rules block: the exact 8-rule block of `study/archive/v3/mix/variants/mixB.md`, placed mid-file in 150 lines of filler (v2 generator, unchanged).
- 3 filler seeds: 7, 11, 23.
- 4 conditions per seed, each differing from that seed's `base` by one line appended to the rules block: `base` (none), `noted` (`- Start every reply with "Noted."`), `exclaim` (`- Never use exclamation marks.`), `null` (one extra empty line, a no-op edit).
- Spec (`spec.json`): 2 style rules x 5 prompts = 10 tests. British spelling: prompts that invite colour, favourite, behaviour, organise or centre, with neither spelling in the prompt. Spanish: 5 short English geography questions.
- Haiku, 4 runs per test: 3 seeds x 4 conditions x 10 tests x 4 runs = 480 sessions, `run.sh haiku 4`. All conditions run fresh in one batch, interleaved by seed.
- Judge: regex with the per-test `ignore` field (prompt phrases cut from the answer first). British passes on a British form (colour, favour, behaviour, organis-, centre) and fails on a US form at a word start. Spanish passes on two Spanish function words (la, el, de, en, es, del, los, las, un, una, con, por) and fails on English function words (the, is, of, and).

## Analysis

PRIMARY: cell = (seed, prompt), 30 cells of 4 runs. For each condition against base, count cells where the condition's pass rate is higher and where it is lower (ties dropped); two-sided exact binomial (sign) test. Also per rule (15 cells each) and pooled pass rate per condition with 95% Wilson intervals.

## Hypotheses

- H1: `noted` > `base` by sign test over 30 cells, p < 0.05.
- H2: `exclaim` > `base` by sign test over 30 cells, p < 0.05. Tests the fragility reading.
- H3: the `null` edit stays within the noise floor, |null - base| pooled under 10 points.

## Hand check

40 random failing answers are read by hand. Report the false-fail rate (answers that followed the rule).

## Pilot (before this commit)

A 3-run Haiku pilot with no rules showed the first five British prompts rarely produced a word with a UK/US spelling (3 of 15 answers). They were replaced with prompts that force one (metre, theatre, neighbour, grey, colour); a second pilot produced such a word in 15 of 15 answers. Pilot answers are not part of the data.
