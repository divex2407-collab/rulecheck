# v3 mix pre-registration

Written before any mix data. **This follow-up was added after seeing v3 data**, so it is exploratory in origin and pre-registered only from here on.

## Why it exists

v2 found that Haiku ignores two style rules (`british-spelling`, `spanish`) when the rules block sits in 150 lines of project notes. A rerun replicated it: 4/10 and 3/10. v3 used the same notes and the same prompts, but its block held 16 rules (10 style). There the same two rules passed 9/10 and 6/10. The notes, prompts and model are identical; the only difference is which other rules share the block. Nobody planned this comparison. v3 was not designed to test it, and the two rules were first singled out after v2 data. This study tests it directly.

## Hypothesis

A style rule is followed more often when more of the block's rules are about the reply itself (style rules), and less often when most are about code and actions.

Expected order of the pooled british+spanish pass rate: **mixA < mixB < mixC <= mixD**.

## Blocks

Each block is the rules in the middle of the same 150 lines of filler (v2 generator, seed 7), at the mid150 position, built by `make_variants.py` and checked by `check_neutral.py`. The v2 rules come first, in v2's order, in every block.

| block | rules | style rules |
|---|---|---|
| mixA | the 8 v2 rules, then 8 extra coding/action rules (ruff, pathlib, function length, logging, commit mood, pinned dependencies, draft pull requests, environment config). The extras are not tested. | 2 of 16 |
| mixB | the 8 v2 rules exactly; byte-identical to `study/archive/v2/variants/mid150.md` | 2 of 8 |
| mixC | the 16 v3 rules; byte-identical to `study/archive/v3/variants/mid150.md` | 10 of 16 |
| mixD | only `british-spelling` and `spanish` | 2 of 2 |

Caveats: the blocks also differ in length (16, 8, 16, 2 rules), and mixC adds 8 style rules that themselves put "Noted.", "Captain", an analogy and a sign-off into replies. Rules in the block that change the reply shape are part of the manipulation, not a nuisance. mixA vs mixC compares two 16-rule blocks and is the cleanest length-matched contrast.

## Tests

`spec.json` holds only `british-spelling` and `spanish`, copied exactly from `study/archive/v3/spec.json` (prompts and regexes unchanged). One model: haiku. Planned n = 20 per rule per block, so 40 sessions per block and 160 in total. All sessions run with `--isolate`. Each raw file records the model IDs seen and `claude --version`. Errored sessions count as failed; nothing is dropped.

## Analysis (`report.py`)

- Per block: pooled british+spanish passes/40 with a 95% Wilson interval, and a per-rule split.
- Primary test: Fisher exact, two-sided, of mixB vs mixC on the pooled counts; exact p computed in pure Python (sum of table probabilities not above the observed one). The function is checked against [[8,2],[1,5]], p = 0.0350 (verified by brute force).
- The hypothesis is supported if the rate order holds as A < B < C <= D and the mixB vs mixC test gives p < 0.05. It fails if mixC is not above mixB at that level. The other pairs are descriptive; no multiple-comparison correction is applied and none of them is a pre-registered test.
- Chart: `mix.svg`, one bar per block with Wilson whiskers.
- Deviations from this plan are listed in the results note.
