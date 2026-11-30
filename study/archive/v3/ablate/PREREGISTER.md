# v3 ablate pre-registration

Written before any ablate data. **This follow-up tests a post-hoc explanation from `study/archive/v3/mix`**, so it is exploratory in origin and pre-registered only from here on.

## Why it exists

In mix, haiku followed `british-spelling` and `spanish` far more often in mixC (the 16-rule v3 block) than in mixB (the 8 v2 rules): 30/40 against 7/40, pooled. We did not predict the size of that gap. The explanation offered afterwards: a block that holds rules which visibly change every reply (`Start every reply with "Noted."`, `Address the user as "Captain".`) pulls the other style rules along. This study tests the explanation by adding one such rule to mixB.

## Blocks

All blocks sit at the mid150 position in the same 150 lines of filler as mixB (v2 generator, seed 7). Each abl variant is mixB with exactly one line appended to the rules block, checked by `diff` and by `check_neutral.py`. The wording is v3's, copied from `study/archive/v3/make_variants.py`.

| block | rules |
|---|---|
| abl0 | mixB unchanged (the 8 v2 rules). Its data is reused from `study/archive/v3/mix/raw/haiku_mixB.json`, n=20 per rule; no new sessions. |
| ablNoted | mixB plus `- Start every reply with "Noted."` |
| ablCaptain | mixB plus `- Address the user as "Captain".` |
| ablExclaim | mixB plus `- Never use exclamation marks.` A whole-reply rule that usually leaves no visible mark. |

## Tests

Prompts and regexes: `study/archive/v3/mix/spec.json` (`british-spelling`, `spanish`), unchanged. All sessions run with `--isolate`. Errored sessions count as failed; nothing is dropped. Each raw file records model IDs seen and `claude --version`.

Part 1, haiku: n = 20 per rule per new block, so 40 sessions each for ablNoted, ablCaptain and ablExclaim (120 new sessions).

- **H1.** ablNoted and ablCaptain each beat abl0 on pooled british+spanish passes/40. Each is a one-sided Fisher exact test (block above abl0), alpha 0.05, Holm-corrected over these 2 tests. H1 holds only if both reject.
- **H2 (descriptive).** ablExclaim is not more than 10 percentage points above abl0. No test.

Part 2, cross-model: sonnet and opus on mixB and mixC, n = 20 per rule per block (variants and spec from mix, output in `ablate/raw/`; 160 sessions). The sonnet and opus runs use no prefill (`run.sh` never passes `--prefill`).

- **H3 (descriptive).** The mixB vs mixC gap (pooled rate, C minus B) is smaller on sonnet and on opus than on haiku. Haiku's gap comes from `mix/raw`. No test.

Hand check: after the runs, every failing answer for british-spelling and spanish in haiku mixB and mixC is labelled by hand as a true fail or a regex false fail (a reply that obeys the rule but the regex missed). `report.py --list-fails` prints them; labels go in `handcheck.json` as `{"mixB/spanish": ["true", "regex", ...]}`, in the listed order. The report gives the false-fail rate. A high rate would mean the mixB vs mixC gap partly measures the regex, not the model.

## Analysis (`report.py`)

Per-block pooled passes/40 with 95% Wilson intervals and a per-rule split; the two Fisher p-values with Holm adjustment; the H2 gap; the cross-model table with gaps; the hand-check rate; `ablate.svg` (haiku blocks). Only H1 is a confirmatory test. Deviations are listed in the results note.
