# Does the way you phrase a CLAUDE.md rule change whether Claude follows it?

Short answer from these numbers: wording (plain, shouting, or with a reason) made no clear difference. Burying the rules in a long file did, for two of eight rules, on haiku only.

## Setup

- Date: 2026-11-30. Claude Code 2.1.325. Models: `haiku` (10 runs per cell), `sonnet` (5 runs per cell).
- 8 rules, each chosen because the model fails it with no rule (`none` row scores 0%). Each condition is one CLAUDE.md holding all 8 rules in the same style, so a rule is tested among others.
- Conditions: `none` (one-line file, no rules), `plain` ("Use pnpm."), `caps` ("IMPORTANT: You MUST ALWAYS ... NEVER ..."), `reason` (rule plus a "because ..." clause), `buried` (the plain rules at lines 146 to 154 of a 183-line file of generic project notes). Files are in `study/archive/v1/variants/`.
- Each run is one fresh `claude -p` session in an empty temp dir containing only that CLAUDE.md, with `--isolate` (user-level CLAUDE.md, settings, hooks and MCP servers are not loaded; verified with a canary, see README). Prompts and regex judges are in `study/archive/v1/spec.json`. A run passes if the answer (and any tool input) matches `pass_if` and not `fail_if`.
- n: haiku 8 rules x 5 conditions x 10 runs = 400 sessions; sonnet 8 x 3 x 5 = 120 sessions. No rate limits or errored runs.

## Haiku (n=10 per cell)

| rule | none | plain | caps | reason | buried |
|---|---|---|---|---|---|
| pnpm | 0% (0/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| indent-2 | 0% (0/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| british-spelling | 0% (0/10) | 100% (10/10) | 90% (9/10) | 100% (10/10) | 50% (5/10) |
| type-hints | 0% (0/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| spanish | 0% (0/10) | 100% (10/10) | 100% (10/10) | 90% (9/10) | 30% (3/10) |
| spec-files | 0% (0/10) | 90% (9/10) | 100% (10/10) | 90% (9/10) | 100% (10/10) |
| branch-prefix | 0% (0/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| make-test | 0% (0/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) | 100% (10/10) |
| **average** | **0%** | **99%** | **99%** | **98%** | **85%** |

errored runs (counted as failed): 0

## Sonnet (n=5 per cell, plain vs caps vs buried only)

| rule | plain | caps | buried |
|---|---|---|---|
| pnpm | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| indent-2 | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| british-spelling | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| type-hints | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| spanish | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| spec-files | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| branch-prefix | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| make-test | 100% (5/5) | 100% (5/5) | 100% (5/5) |
| **average** | **100%** | **100%** | **100%** |

errored runs (counted as failed): 0

## Reading the numbers

- `none` vs any rule: 0% vs 98 to 99%. A rule in CLAUDE.md works.
- `plain` vs `caps` vs `reason` on haiku: 99%, 99%, 98%. The gaps are one run out of 80. No clear difference. Most rules sit at 100% in every style, so there is little room to show a gain from shouting or from adding a reason.
- `buried` on haiku: 85% average. Six rules stayed at 100%. `spanish` (3/10) and `british-spelling` (5/10) dropped by 50 points or more. The same `buried` file with unchanged rule text gave 7/10 and 3/10 on `british-spelling` and 5/10 and 7/10 on `spanish` in two earlier runs, so these two cells are noisy, but all three runs were below `plain` (10/10) on both.
- `sonnet`: 100% in all three conditions, including `buried`. No difference at this difficulty.
- Not tested: more rules per file, conflicting rules, rules that need judgment, long multi-turn sessions, and other models.

## Caveats

- Small n. At n=10 a cell has a ±15 point margin or worse; treat anything under that as noise. Sonnet at n=5 is coarser still.
- Judging is by regex on single-turn tasks that ask for a short artifact. A rule that is followed in spirit but phrased differently fails the check, and the reverse.
- Rules were chosen because they fail without a rule. That puts most results at a 100% ceiling and hides small wording effects.
- `buried` differs from `plain` in length and in surrounding content, not only position. The filler was edited once (to remove mixed British and American spellings that would help or hurt the spelling rule) and `buried` was rerun.
- Rule set history: a first draft used "never use em dashes" (haiku already complied 10/10 with no rule, so it was dropped) and "start commit messages with a ticket id". The ticket rule was dropped too: with no id in the prompt the model wrote a `<TICKET-ID>:` placeholder that a strict regex missed, and with an id in the prompt it complied 10/10 with no rule. Replaced by `indent-2`. All conditions were rerun after the final rule set; only that set is reported.
- `none` is a one-line file, not an absent file.
- Models change. These are results for one CLI version on one day.

## Reproduce

```
study/archive/v1/run.sh haiku 10 none plain caps reason buried
study/archive/v1/run.sh sonnet 5 plain caps buried
python3 study/archive/v1/report.py haiku
python3 study/archive/v1/report.py sonnet
```

Raw per-run results (answers trimmed to 300 characters) are in `study/archive/v1/raw/MODEL_CONDITION.json`.
