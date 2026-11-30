# burial extend: pre-registration

Written before any extension data.

## Why

The burial study tested 8 of the 24 rules in study/real, picked because they scored under 100% with the file. That is selection on the outcome (regression to the mean). The original 8 were seen. This extension runs the other 16 rules, the complement, so all 24 are covered. The 16 new rules' burial answers have not been seen.

## Rules

The 16 rules of study/real not in study/burial: deno cargo-check, format-lint, no-deno-test; prisma pnpm, arktype, no-any; prometheus signoff, pr-title, release-notes; pydantic-ai no-coauthor, uv-pytest, pr-title, make-install; zod nub, lower-comments, ts-tests. Rule lines: `rules.json`. Prompts and regexes are unchanged.

## Conditions, models, sessions

Same as burial: full (real file), alone (rule line only), top (rule line moved to the top). Models `haiku` and `sonnet` (claude-haiku-5-5, claude-sonnet-5-5), 3 runs. 16 rules x 3 prompts x 3 conditions x 3 runs = 432 sessions per model, 864 total.

## Tests

Primary: pooled rule-level exact two-sided sign test, top > full, over all 24 rules x 2 models (unit = rule x model, pass rate over its 3 prompts and all runs, ties dropped). Secondary: alone > full the same way; Holm over these two on the pooled p, alpha 0.05. Per model, the prompt-level sign test with a cluster bootstrap CI by rule (2000 resamples, seed 0), the 16 new rules alone, and the original 8 alone (post hoc). The regex judge is primary and unchanged.

## Prediction

Rules already at 100% with the file cannot rise, so I expect many ties and a smaller effect than in the selected 8. A near-zero effect on the new 16 would mean the earlier result was largely selection.

## Exclusions

Errored runs are not counted. No prompt, regex or rule edits after this commit.

## Pilot

Before this commit: haiku, 1 run, condition top, on prometheus/signoff and pydantic-ai/uv-pytest (6 sessions, 6 of 6 pass).  Output is in `pilot/` and excluded from analysis. prisma/pnpm shares its rule line with the original prisma/no-npx, so those two rules have identical alone and top files and correlated results.
