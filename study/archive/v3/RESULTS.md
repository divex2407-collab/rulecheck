# v3: do style rules survive when other rules sit next to them?

> v4 (pre-registered replication, 5 prompts x 3 filler files) supersedes the ablation below: "Noted." held (45% to 76%), the unrelated control did not. See [../v4/PREREGISTER.md](../v4/PREREGISTER.md) and the README.

Short answer: on Haiku, whether two style rules get followed depends on which other rules share the block. The same two rules passed 7/40 next to 8 coding-heavy rules and 30/40 next to 16 rules that include more style rules. I predicted why and the prediction failed.

![Haiku: british-spelling + spanish pass rate by rules block](mix/mix.svg)

## Where this comes from

[v2](../v2/RESULTS.md) used 8 rules, two of them style rules (British spelling, reply in Spanish). Haiku followed the style rules 37/40 with the rules alone and 6/40 once they sat in 150 lines of project notes. I reran that exact file this week and it replicated: british 4/10, spanish 3/10. That probe is not in `raw/`.

v3 used 16 rules, 10 of them style rules, in 9 conditions ([PREREGISTER.md](PREREGISTER.md)). Honest note: I wrote the plan before the data, but I committed it after the Haiku runs, so the commit history does not prove the order. In the same 150 lines of notes, Haiku style rules held at 94%.

Same notes, same prompts, same model. The only difference was the other rules in the block. So I pre-registered a follow-up, [mix](mix/PREREGISTER.md), and committed it before its data.

## Confirmed: the mix test

Haiku, 20 runs per rule per block, 150 lines of notes, rules block in the middle.

| block | style rules in block | british + spanish passes/40 (95% Wilson) |
|---|---|---|
| mixA: 8 v2 rules + 8 extra coding rules | 2 of 16 | 10/40 = 25% [14-40] |
| mixB: the 8 v2 rules | 2 of 8 | 7/40 = 18% [9-32] |
| mixC: the 16 v3 rules | 10 of 16 | 30/40 = 75% [60-86] |
| mixD: the two style rules alone | 2 of 2 | 17/40 = 42% [29-58] |

The pre-registered test, mixB vs mixC, Fisher exact, two-sided: [[7,33],[30,10]], p < 0.0001. Confirmed.

The pre-registered order did not hold. I predicted mixA < mixB < mixC <= mixD. The data say B < A < D < C. The two rules alone (mixD) scored 17/40, below mixC. Eight extra coding rules (mixA) scored 10/40, about the same as mixB. So the share of coding rules is not the cause.

By rule (passes/20): british-spelling 9, 3, 20, 11 and spanish 1, 4, 10, 6 for mixA to mixD.

Exploratory reading, not tested: mixC also holds rules that change every reply ("start with Noted.", a sign-off, "Captain", an analogy). A reply-shaping rule may pull the rest of the block along with it. The mixC rules are a confound: the block differs in rule type and in what the other rules do to the reply.

## The v3 table

Haiku, n=10 per rule per cell (100 style and 60 action sessions per condition). H1 to H3 were pre-registered.

| condition | style rules | action rules |
|---|---|---|
| L0 | 98/100 = 98% [93-99] | 59/60 = 98% [91-100] |
| L0scope | 98/100 = 98% [93-99] | 60/60 = 100% [94-100] |
| mid150 | 94/100 = 94% [88-97] | 60/60 = 100% [94-100] |
| mid150scope | 92/100 = 92% [85-96] | 60/60 = 100% [94-100] |
| mid150rel | 91/100 = 91% [84-95] | 60/60 = 100% [94-100] |
| d100k | 80/100 = 80% [71-87] | 56/60 = 93% [84-97] |
| d100kscope | 85/100 = 85% [77-91] | 60/60 = 100% [94-100] |
| realrepo | 96/100 = 96% [90-98] | 53/60 = 88% [78-94] |
| realreposcope | 96/100 = 96% [90-98] | 53/60 = 88% [78-94] |

![Haiku and Sonnet: style vs action rules](ruletype.svg)

Pre-registered hypotheses:

- H1 (style rules drop 20 points or more, L0 to mid150): failed. 98% to 94%.
- H2 (at least 5 of 10 style rules drop 20 points or more): failed. 1 of 16 rules, spanish.
- H3 (scope line restores style rules in mid150): not supported. 94% without it, 92% with it.
- H4 (drop and restoration in the real repo): nothing to restore. Style rules were 96% with or without the scope line.
- H5 (Sonnet and Opus drop less than Haiku): partly. Opus was not run in v3.

## The scope line

The line is: "These rules apply to every reply, including questions that have nothing to do with this project."

- v2, 8-rule block, Haiku: style rules went from 6/40 to 34/40. Same 150 lines, one added line.
- v3, 16-rule block, Haiku: no measurable effect. Compliance was already 92 to 94%, so there was little to restore.

Both results stand. The line helps where the block is losing its style rules and does nothing where it is not.

## Depth

![Scope line, per condition](scope.svg)

After one earlier turn of about 100k tokens, Haiku style rules fell from 98% to 80% (85% with the scope line). Counting from the per-rule table, 6 of the 10 style rules fell 20 points or more from L0 to d100k, led by no-exclaim (10/10 to 5/10). Action rules stayed at 93 to 100%. Sonnet style rules went from 98% to 90%. Sonnet's drop is mostly metric-only: 4/5 at L0, 0/5 at d100k. These depth counts are exploratory; the pre-registered drop was L0 to mid150.

## Other models

Sonnet, n=5 per rule: 90 to 98% on style rules in all four conditions (L0 98%, mid150 96%, d100k 90%, realrepo 92%). Action rules 30/30 in every condition. Opus ran in v2 only (100% in 3 conditions, n=5). It was planned for v3 and not run.

## Real repo

The working directory was a copy of this project. Haiku style rules: 96%, with or without the scope line. Action rules read 88%, because spec-files scored 3/10. That test's prompt names `src/utils/slugify.ts`, and this Python repo has no such file, so Claude correctly said it does not exist. That is a flaw in the test design and a deviation from the plan, not a rule failure. The other five action rules scored 50/50.

## Ablation

Pre-registered and committed before its data (commit 48f9ed2): [ablate/PREREGISTER.md](ablate/PREREGISTER.md). Question: does one reply-shaping rule explain why mixC beats mixB? Test: add one line to the 8-rule block (mixB, called abl0 here). Haiku, n=20 per rule, so 40 answers per cell.

![Haiku: mixB plus one rule](ablate/ablate.svg)

| block | british + spanish passes/40 (95% Wilson) | british | spanish |
|---|---|---|---|
| abl0 (8 rules) | 7/40 = 18% [9-32] | 3/20 | 4/20 |
| + `Start every reply with "Noted."` | 30/40 = 75% [60-86] | 17/20 | 13/20 |
| + `Address the user as "Captain".` | 26/40 = 65% [50-78] | 17/20 | 9/20 |
| + `Never use exclamation marks.` (control) | 22/40 = 55% [40-69] | 17/20 | 5/20 |

- H1 (the two reply-shaping rules lift compliance over abl0): confirmed, Holm p < 0.0001 for both.
- H2 (the control stays within 10 points of abl0): failed. The control lifted compliance by 37.5 points.
- British spelling went from 3/20 to 17/20 with any of the three lines. Spanish went from 4/20 to 13, 9 and 5; the largest lifts came with the reply-shaping rules (descriptive only).
- Reading: Haiku's compliance with style rules is fragile. One extra line, even an unrelated one, moved it by 15 to 23 answers out of 40. The idea that reply-shaping rules pull the others along is only partly supported (Spanish only, descriptive).

Other models, mixB vs mixC, n=20 per rule: Sonnet 39/40 vs 40/40, Opus 40/40 vs 40/40. The effect is Haiku-only.

Hand check ([HANDCHECK.md](ablate/HANDCHECK.md)): I labelled all 43 failing answers in mixB and mixC. 7 were regex false fails (the answer wrote "colour" but echoed "theme color" from the prompt). With that stricter judge, mixB scores 14/40 against 30/40 for mixC (Fisher p = 0.0003), so the gap holds. v2 used the same prompt, so its numbers carry the same flaw. All Spanish failures were real English replies.

Scope line: in v2 it took the 8-rule block from 6/40 to 34/40. In v3, with the 16-rule block, it did nothing measurable (null result; compliance was already high).

Probe rerun of the v2 file: [probe/haiku_v2mid150_rerun.json](probe/haiku_v2mid150_rerun.json).

## Wrapper wording

Claude Code wraps CLAUDE.md in a system reminder: "Codebase and user instructions are shown below. Be sure to adhere to these instructions. IMPORTANT: These instructions OVERRIDE any default behavior and you MUST follow them exactly as written." The drop in v2 and mix happens despite that wording.

## Deviations from the plan

- Sonnet ran 4 of 9 conditions at n=5, not all 9 at n=10. Opus was not run.
- The spec-files test was flawed under realrepo (above).
- The plan was committed after the Haiku runs. The mix follow-up came after seeing v3 data; it was pre-registered before its own data.

## Limits

- Judging is by regex. A rule followed in other words counts as a fail, and I did not read each failing answer.
- Filler is generated text, not a real project's notes.
- Every task is one turn. The earlier-turn prefill is one synthetic turn.
- The effect lives in Haiku. Sonnet (v3, n=5) and Opus (v2 only) stayed at 90 to 100%, and the rule-mix test ran on Haiku only.
- Cells are 10 or 20 runs. Intervals are wide. Runs are treated as independent.
- The mixC rules are a confound (above), and my explanation of it is untested.
- One CLI version and one day of model aliases: claude-haiku-5-5, claude-sonnet-5-5, Claude Code 2.1.325.
- Total: 4976 sessions across v2 and v3. That is 2680 in v2, 1760 in v3, 160 in mix, 120 in the ablation, 160 for Sonnet and Opus on mixB and mixC, plus a 16-session pilot and 80 probe sessions. The pilot and probes are not in `raw/`.

## Rerun it

```
python3 study/archive/v3/make_variants.py
python3 study/archive/v3/check_neutral.py
study/archive/v3/run.sh haiku 10 L0 L0scope mid150 mid150scope mid150rel d100k d100kscope realrepo realreposcope
study/archive/v3/run.sh sonnet 5 L0 mid150 d100k realrepo
python3 study/archive/v3/report.py
python3 study/archive/v3/mix/make_variants.py
study/archive/v3/mix/run.sh haiku 20 mixA mixB mixC mixD
python3 study/archive/v3/mix/report.py
python3 study/archive/v3/ablate/make_variants.py
study/archive/v3/ablate/run.sh haiku 20 ablNoted ablCaptain ablExclaim mixB mixC
study/archive/v3/ablate/run.sh sonnet 20 mixB mixC
study/archive/v3/ablate/run.sh opus 20 mixB mixC
python3 study/archive/v3/ablate/report.py
```

Raw results are in `raw/` and `mix/raw/`. The intervals and the Fisher test come from the report scripts, not from `rulecheck.py`.
