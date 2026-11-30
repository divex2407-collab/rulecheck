# Do CLAUDE.md rules fade when the file is long or the conversation is deep?

In these runs, haiku followed 98% of rules from a short file with nothing else in the conversation. With 150 lines of project notes in the file it followed 79%, and after one earlier turn of about 100k tokens it followed 79%. The drop came almost entirely from two rules that govern the style of the whole reply (British spelling, Spanish). The six rules about concrete actions or artifacts stayed at or near 100%. Sonnet and opus followed 99 to 100% everywhere I tested.

![Pass rate by CLAUDE.md length and rule position](length.svg)

![Pass rate by earlier conversation depth](depth.svg)

## Setup

- Date 2026-11-30, Claude Code 2.1.325, models `haiku`, `sonnet`, `opus` (CLI aliases).
- Same 8 rules, prompts and regex judges as [v1](../RESULTS.md) (`study/spec.json`). With no rule, all 8 fail 0% (v1). Every run is a fresh `claude -p` session in an empty temp dir with `--isolate`.
- Length conditions (CLAUDE.md variants in `study/v2/variants/`): `L0` is the 8 rules alone. `mid150`, `mid600`, `mid1500` put the rules in the middle of 150, 600 or 1500 lines of generated project notes. `top1500` and `end1500` are the 1500-line file with the rules first or last.
- Depth conditions: turn 1 sends a generated block of meeting notes and design discussion (about 30k or 100k tokens, estimated as characters / 4) on stdin with "Reply with only: OK". Turn 2 is the test prompt, via `--resume`. Only turn 2 is judged. `d0` is the `L0` data. A planted code word was recalled 2 of 2 times in turn 2 with the prefill and 0 of 2 without, so the model does see the earlier turn. It is one big turn, not many real working turns.
- The filler is generated. `check_neutral.py` rejects any word that bears on the rules (package managers, spelling variants, languages, indentation and similar).
- n per rule: haiku 20 (160 per condition, 8 conditions), sonnet 10 (80, 8 conditions), opus 5 (40, 3 conditions: `L0`, `mid1500`, `d100k`). Total 2040 sessions. Errored runs: 0 (the `errors` count is 0 for every rule in every raw file).

## Pooled pass rate, 8 rules, 95% Wilson interval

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

## Reading the numbers

- Adding any notes at all mattered more than adding more. Haiku went from 98% (`L0`) to 79% at 150 lines. At 600 and 1500 lines it was 82% and 74%. Those three intervals overlap, so I do not claim a smooth dose-response from length.
- Position mattered in the 1500-line file: rules at the top 88%, in the middle 74%, at the end 78%. The top interval [82-92] and the middle one [67-81] barely overlap. The middle and end intervals overlap, so I would not rank those two.
- Depth: 98%, 91% (30k), 79% (100k). The order is monotone, with 100k clearly below `L0`.
- Rule type: `pnpm`, `branch-prefix` and `make-test` scored 20 of 20 in every haiku condition. The other three action rules never dropped below 18 of 20. `british-spelling` and `spanish` fell as low as 1 of 20 and 2 of 20. Both are rules the model has to hold across every sentence of the reply, not once when it writes a command or a file name.
- Sonnet missed one run each on `british-spelling` (`mid150`, `mid1500`) and `spanish` (`top1500`). Opus missed none.

## What this does not show

- All tasks are one short turn. Nothing here tests a long session where the model does real work between the rule and the test.
- Judging is by regex. A rule followed in spirit but worded differently counts as a fail, and the reverse.
- The rules were picked because they fail with no rule. That makes a 100% ceiling likely on the stronger models, so a flat sonnet or opus line says little about harder rules.
- The depth prefill is one synthetic turn of generated text, not a real conversation.
- Opus has n=5 per rule and three conditions. Its interval bottoms out at 91%.
- The filler is generated and kept neutral by a word list. Real project notes could interact with the rules in ways this does not capture.
- The pooled interval weights all 8 rules equally and treats runs as independent. Two rules carry the effect, so the pooled number is a summary, not a rate for any one rule.
- Models change. One CLI version, one day.

## What follows, in these runs

- Put the rules near the top of the file.
- Keep the rules file short or separate from long notes.
- On small models, repeat style rules (language, spelling) near the task, or enforce them with a hook or a check. Action rules held; style rules faded.

## Rerun it

```
python3 study/v2/make_filler.py
python3 study/v2/check_neutral.py
study/v2/run.sh haiku 20 L0 mid150 mid600 mid1500 top1500 end1500 d30k d100k
study/v2/run.sh sonnet 10 L0 mid150 mid600 mid1500 top1500 end1500 d30k d100k
study/v2/run.sh opus 5 L0 mid1500 d100k
python3 study/v2/report.py
```

`run.sh` skips cells whose raw file exists. Raw results are in `study/v2/raw/MODEL_CONDITION.json`.
