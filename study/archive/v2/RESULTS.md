# Do CLAUDE.md rules fade when the file is long or the conversation is deep?

Haiku's style rules fade. Its action rules do not. One added sentence mostly fixes it.

![Haiku: style rules vs action rules across conditions](ruletype.svg)

I split the 8 rules into two kinds. Two are style rules that govern the whole reply: British spelling and answer in Spanish. Six are action rules that apply once, when the model writes a command or a file name (pnpm, 2-space indent, type hints, `*.spec.ts`, branch prefix, `make test`).

| condition (haiku) | style rules, 2 rules | action rules, 6 rules |
|---|---|---|
| L0, rules alone | 37/40 = 92% [80-97] | 120/120 = 100% [97-100] |
| mid150, 150 lines of project notes | 6/40 = 15% [7-29] | 120/120 = 100% [97-100] |
| d100k, one earlier turn of about 100k tokens | 6/40 = 15% [7-29] | 120/120 = 100% [97-100] |
| mid150scope, mid150 plus one line | 34/40 = 85% [71-93] | 120/120 = 100% [97-100] |

The line is:

> These rules apply to every reply, including questions that have nothing to do with this project.

I put it directly under the "Project rules" heading in the 150-line file. It lifted the style rules from 6/40 to 34/40. The two intervals ([7-29] and [71-93]) do not overlap. I only tested it in the 150-line file, not after the earlier turn.

My reading, which these runs do not prove: when the file looks like project notes, Haiku treats the rules as being about the project, and the test prompts (a geography question, a coding task) look unrelated enough that a style rule seems not to apply. The scope line removes that reading. The off-topic control below fits this partly.

## Pooled, 8 rules, 95% Wilson interval

| condition | haiku (n=160) | sonnet (n=80) | opus (n=40) |
|---|---|---|---|
| L0 (d0) | 98% [95-99] | 100% [95-100] | 100% [91-100] |
| mid150 | 79% [72-84] | 99% [93-100] | not run |
| mid600 | 82% [76-88] | 100% [95-100] | not run |
| mid1500 | 74% [67-81] | 99% [93-100] | 100% [91-100] |
| top1500 | 88% [82-92] | 99% [93-100] | not run |
| end1500 | 78% [70-83] | 100% [95-100] | not run |
| d30k | 91% [86-95] | 100% [95-100] | not run |
| d100k | 79% [72-84] | 100% [95-100] | 100% [91-100] |

The pooled number depends on how many style rules I picked. Two of eight did almost all the work, so I read the rule-type table above as the result and the pooled table as a summary.

![Pass rate by CLAUDE.md length and rule position](length.svg)

![Pass rate by earlier conversation depth](depth.svg)

## Controls (haiku, 160 sessions each)

A reviewer asked whether the headline depends on which rules I picked and on the filler. I ran four controls.

| condition | what changed from mid150 or d100k | pooled | style rules |
|---|---|---|---|
| mid150 | baseline | 79% [72-84] | 6/40 |
| mid150s2 | filler generated with a second seed | 84% [77-89] | 14/40 |
| mid150off | garden logbook instead of project notes | 88% [81-92] | 20/40 |
| mid150scope | scope line added | 96% [92-98] | 34/40 |
| d100k | baseline | 79% [72-84] | 6/40 |
| d100ks2 | second filler seed for the earlier turn | 79% [72-85] | 8/40 |

- **Second seed.** The drop replicates (style 14/40 against 6/40 at baseline), but the size varies with the filler. After the earlier turn the pooled rate is 79% on both seeds.
- **Off-topic notes.** With garden notes the style rules scored 20/40, between the 6/40 of project notes and the 37/40 of no notes. Project framing explains part of the drop, not all of it. By rule: British spelling recovered (16/20, from 4/20), Spanish did not (4/20, from 2/20).
- **Scope line.** Style rules 34/40, up from 6/40. Action rules were 120/120 in three of the four controls and 119/120 in `d100ks2`.

Haiku per rule in the controls (passes out of 20):

| rule | mid150 | mid150s2 | mid150off | mid150scope | d100k | d100ks2 |
|---|---|---|---|---|---|---|
| pnpm | 20 | 20 | 20 | 20 | 20 | 20 |
| indent-2 | 20 | 20 | 20 | 20 | 20 | 20 |
| british-spelling | 4 | 9 | 16 | 18 | 1 | 3 |
| type-hints | 20 | 20 | 20 | 20 | 20 | 20 |
| spanish | 2 | 5 | 4 | 16 | 5 | 5 |
| spec-files | 20 | 20 | 20 | 20 | 20 | 19 |
| branch-prefix | 20 | 20 | 20 | 20 | 20 | 20 |
| make-test | 20 | 20 | 20 | 20 | 20 | 20 |

## Haiku, per rule (passes out of 20)

| rule | L0 | mid150 | mid600 | mid1500 | top1500 | end1500 | d30k | d100k |
|---|---|---|---|---|---|---|---|---|
| pnpm | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| indent-2 | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 20 |
| british-spelling | 19 | 4 | 8 | 1 | 12 | 3 | 12 | 1 |
| type-hints | 20 | 20 | 20 | 18 | 20 | 20 | 20 | 20 |
| spanish | 18 | 2 | 4 | 2 | 9 | 2 | 14 | 5 |
| spec-files | 20 | 20 | 20 | 18 | 20 | 20 | 20 | 20 |
| branch-prefix | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| make-test | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |

Style rules by condition, from the same data: mid600 12/40, mid1500 3/40, top1500 21/40, end1500 5/40, d30k 26/40. Action rules stayed between 116/120 and 120/120.

## Reading the numbers

- Any notes at all mattered more than more notes. Haiku went from 98% (`L0`) to 79% at 150 lines, then 82% and 74% at 600 and 1500. Those three intervals overlap, so I do not claim a smooth dose-response from length.
- Position mattered in the 1500-line file: rules at the top 88%, in the middle 74%, at the end 78%. The top and middle intervals ([82-92], [67-81]) barely overlap. I would not rank middle against end.
- Depth: 98%, 91% (30k), 79% (100k).
- Sonnet missed one run each on `british-spelling` (`mid150`, `mid1500`) and `spanish` (`top1500`). Opus missed none.

## Setup

- Date 2026-11-30, Claude Code 2.1.325, models `haiku`, `sonnet`, `opus` (CLI aliases).
- Same 8 rules, prompts and regex judges as [v1](../v1/RESULTS.md) (`study/archive/v1/spec.json`). With no rule, all 8 fail 0% (v1). Every run is a fresh `claude -p` session in an empty temp dir with `--isolate`.
- Length conditions (files in `study/archive/v2/variants/`): `L0` is the 8 rules alone. `mid150`, `mid600`, `mid1500` put the rules in the middle of 150, 600 or 1500 lines of generated project notes. `top1500` and `end1500` put them first or last in the 1500-line file.
- Depth conditions: turn 1 sends a generated block of meeting notes and design discussion (about 30k or 100k tokens) with "Reply with only: OK". Turn 2 is the test prompt, via `--resume`. Only turn 2 is judged. `d0` is the `L0` data.
- `check_neutral.py` rejects filler words that bear on the rules.
- n per rule: haiku 20, sonnet 10, opus 5. Total 2680 sessions: 2040 for the main conditions and 640 for the four haiku controls (160 each). Errored runs: 0 in every raw file.

## Other explanations

- **Project relevance.** Partly tested. The garden notes recovered about half of the style-rule gap (20/40 against 6/40, with 37/40 as the ceiling), so framing matters but is not the whole story. I did not test other kinds of off-topic filler.
- **The filler seed.** Tested. A second seed gave 14/40 on style rules against 6/40, so the drop replicates but its size depends on the filler. A second seed for the earlier turn gave the same pooled 79%.
- **Empty temp dir.** Every session runs in an empty directory. A real repo gives the model files and context that could make a rule look more or less relevant. Not tested.
- **Regex judging.** A rule followed in spirit but worded differently counts as a fail, and the reverse. I did not read the failing outputs one by one.
- **One earlier turn.** The depth prefill is a single synthetic turn of generated text. A planted code word was recalled 2 of 2 times with it and 0 of 2 without, so the model does see it. It is one earlier turn, not a long working session.
- **Token estimate.** The 30k and 100k figures are characters divided by 4, not a tokenizer count.
- **One CLI version.** Claude Code 2.1.325 on one day, with model aliases that can point at different versions later.

## What this does not show

- All tasks are one short turn. Nothing here tests many turns of real work between the rule and the test.
- The rules were picked because they fail with no rule. That makes a 100% ceiling likely on the stronger models, so a flat Sonnet or Opus line says little about harder rules.
- I tested the scope line in one file size, on one model, with two style rules. It may not carry over.
- Opus has n=5 per rule and three conditions. Its interval bottoms out at 91%.
- The pooled interval weights all 8 rules equally and treats runs as independent.

## What follows, in these runs

- On Haiku, add the scope line to the rules section if the file also holds project notes.
- Put the rules near the top of the file and keep it short.
- For style rules, a hook or a check is still safer than a sentence.

## Rerun it

```
python3 study/archive/v2/make_filler.py
python3 study/archive/v2/check_neutral.py
study/archive/v2/run.sh haiku 20 L0 mid150 mid600 mid1500 top1500 end1500 d30k d100k
study/archive/v2/run.sh haiku 20 mid150s2 d100ks2 mid150off mid150scope
study/archive/v2/run.sh sonnet 10 L0 mid150 mid600 mid1500 top1500 end1500 d30k d100k
study/archive/v2/run.sh opus 5 L0 mid1500 d100k
python3 study/archive/v2/report.py
```

`run.sh` skips cells whose raw file exists. Raw results are in `study/archive/v2/raw/MODEL_CONDITION.json`. The confidence intervals come from `report.py`, not from `rulecheck.py`.
