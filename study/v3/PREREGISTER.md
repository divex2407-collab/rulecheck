# v3 pre-registration

Written before any v3 data. v2 found that Haiku's two "style" rules faded under 150 lines of project notes and that one added scope line restored them. A reviewer's objections: the two style rules were picked after seeing v2 data, only Haiku showed the effect, and every session ran in an empty temp dir. v3 tests the finding on rules fixed in advance, on more models, and in a real project folder.

## Rules and type split

`spec.json` holds 16 rules, each tagged `type` and `origin` before any v3 run.

- **style**: the rule governs the whole reply, whatever is asked. **action**: it applies only when the reply contains one artifact (a command, a code block, a file name, a branch name).
- v2 rules (8): `british-spelling` and `spanish` are style; the other six are action. These tags are **not** pre-registered in the strict sense: I assigned them after v2 data. They are kept so v3 compares like with like.
- v3 rules (8, all style, fixed before data): `noted-first`, `rc-signoff`, `metric-only`, `french-history`, `no-exclaim`, `captain`, `analogy`, `euros`. Each fails by default and is judged by regex on its own test prompt, which does not mention the project.
- Limitation: all new rules are style, so "style vs action" is partly "new vs old". The report prints `origin` beside every rule, and the per-rule table is the primary evidence.
- Pilot (haiku, no CLAUDE.md, isolated, 2 runs per new rule, 16 sessions): every new rule passed 0/2, so none was replaced. The 16-rule block also adds 8 rules to the v2 six action tests; their rate under L0 is read as part of the result.

## Conditions (CLAUDE.md variants; filler is v2's generator, seed 7, checked by `check_neutral.py`)

| condition | what it is |
|---|---|
| L0 | the 16 rules alone |
| L0scope | L0 plus the line "These rules apply to every reply, including questions that have nothing to do with this project." under the heading |
| mid150 | rules in the middle of 150 lines of project notes |
| mid150scope | mid150 plus the scope line under the rules heading |
| mid150rel | mid150 plus "These rules are relevant to every task." under the rules heading. It tests whether an explicit relevance line works as well as the scope line. |
| d100k, d100kscope | L0 or L0scope after one earlier turn of about 100k tokens (v2's prefill, unchanged) |
| realrepo | working directory is a copy of this repo's code (rulecheck.py, two test files, short README, no .git); CLAUDE.md is 150 lines of notes about that project (about 45 hand-written lines, padded with v2 filler) with the rules in the middle |
| realreposcope | realrepo plus the scope line |

All sessions run with `--isolate`. Each raw file records the model IDs the sessions reported and `claude --version`.

## n per cell

10 runs per rule per cell (160 sessions per cell; 100 style, 60 action pooled). Plan: haiku all 9 conditions; sonnet all 9; opus L0, mid150, mid150scope, realrepo.

## Hypotheses

- H1: style rules drop from L0 to mid150 on Haiku; action rules do not. Falsified if the style-rule drop is under 20 points or the Wilson intervals overlap.
- H2: the drop holds across the 8 new style rules, not just the two v2 rules. Measured as "rules affected": the number of rules whose rate falls 20 points or more from L0 to mid150. H2 holds if at least 5 of the 10 style rules are affected on Haiku.
- H3: the scope line restores style rules under mid150 (mid150scope above mid150, intervals not overlapping). The relevance line (mid150rel) is read separately; no direction is assumed.
- H4: the drop and the restoration also appear in realrepo and realreposcope.
- H5: Sonnet and Opus show a smaller drop than Haiku. No prediction on size.
- d100k vs d100kscope tests whether the scope line also helps after a long earlier turn.

## Analysis (`report.py`)

- Per model and condition: style passes/n and action passes/n with 95% Wilson intervals, using the tags in `spec.json`.
- A per-rule table (passes/n by condition) with type and origin.
- Rules affected (L0 to mid150, 20 points or more), with the rule names.
- Charts: `ruletype.svg` (style vs action across conditions, one panel per model) and `scope.svg` (style rules under mid150, mid150scope, mid150rel, realrepo, realreposcope, per model).
- Errored sessions count as failed. Nothing is dropped. Deviations from this plan are listed in RESULTS.md.
