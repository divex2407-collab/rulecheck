# burial: pre-registration

Written before any study data (pilot disclosed below).

## Question

Study/real showed a real agent file beats an empty file, which reviewers call obvious. Sharper question: are rules lost inside long real files? If so, a rule stated alone, or placed first, is followed more often.

## Tests chosen

Selection rule: every rule in study/real under 100% with its file for haiku OR sonnet (`make_variants.py` computes it). That gives 8 rules, 24 tests (3 prompts each), 5 files of 107 to 434 lines: deno/no-force; openai-agents/uv-python, decorators, scripted-model, py-comments; prisma/no-npx; prometheus/go-comments; zod/no-log. Prompts and judge unchanged.

This is selection on the outcome by design. Regression to the mean is a risk: rules picked for a low score will tend to score higher on a rerun. So the `full` arm is rerun now, at the same time as the others, and both arms share that effect.

## Conditions

- full: the real file, unchanged.
- alone: a CLAUDE.md holding only the line(s) containing the rule text.
- top: the real file with those line(s) removed from their place and put at the very top, then a blank line. `make_variants.py` checks the rule text appears exactly once and that top differs from full only by the move.

## Sessions

24 tests x 3 conditions x 3 runs = 216 per model, 432 total (haiku, sonnet), `--isolate`, flags as study/real/run.sh.

## Hypotheses

- H1 (primary): alone follows the rule more than full.
- H2: top follows the rule more than full.
- H3 (exploratory, no test): the alone minus full effect is larger for longer files (Spearman rho over rules).

## Analysis (exactly report.py)

Judge: the regex judge is primary. A claude-judge re-score of saved answers is secondary and exploratory. Unit = (model, prompt), runs summed. Exact two-sided sign test, ties dropped, pooled over both models for H1 and H2; Holm over the two, alpha 0.05. Per-model rows and the per-rule table are descriptive. CI for the pooled pass-rate difference: cluster bootstrap over prompts, `random.Random(0)`, 2000 resamples.

## Exclusions

Runs that error (timeout, no answer) are not counted; a prompt missing from either arm in a model is dropped from that comparison. No prompt, regex or selection edits after this commit.

## Pilot

One test (zod/no-log) ran in all 3 conditions on haiku, 1 run each (3 sessions), to prove the pipeline. Raw files are in `pilot/`; excluded from analysis.
