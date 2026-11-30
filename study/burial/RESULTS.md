# burial: results

Primary judge: the regex judge (`pass_if` / `fail_if`, unchanged from study/real). A claude-judge re-score of the saved answers is secondary and exploratory.

haiku: model IDs claude-haiku-5-5; claude version 2.1.325 (Claude Code)
sonnet: model IDs claude-sonnet-5-5; claude version 2.1.325 (Claude Code)

## H1 (primary): alone > full

| scope | units (model x prompt) | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95%% cluster bootstrap CI] |
|---|---|---|---|---|---|---|
| pooled | 48 | 17 | 3 | 28 | 0.0026 | +20.8 [+11.1, +31.3] |
| haiku | 24 | 13 | 2 | 9 | 0.0074 | +29.2 [+15.3, +44.4] |
| sonnet | 24 | 4 | 1 | 19 | 0.3750 | +12.5 [+0.0, +27.8] |

## H2: top > full

| scope | units (model x prompt) | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95%% cluster bootstrap CI] |
|---|---|---|---|---|---|---|
| pooled | 48 | 20 | 1 | 27 | 0.0000 | +26.4 [+15.3, +38.2] |
| haiku | 24 | 15 | 1 | 8 | 0.0005 | +36.1 [+22.2, +50.0] |
| sonnet | 24 | 5 | 0 | 19 | 0.0625 | +16.7 [+4.2, +31.9] |

Holm over H1/H2 (pooled p): H1 raw 0.0026 adj 0.0026, H2 raw 0.0000 adj 0.0000; reject at alpha 0.05: H1 yes, H2 yes

## per rule (both models pooled; 95% Wilson)

| rule | file lines | full | alone | top |
|---|---|---|---|---|
| deno-no-force | 434 | 0/18 = 0% [0-18] | 5/18 = 28% [12-51] | 9/18 = 50% [29-71] |
| openai-agents-decorators | 107 | 12/18 = 67% [44-84] | 15/18 = 83% [61-94] | 18/18 = 100% [82-100] |
| openai-agents-py-comments | 107 | 15/18 = 83% [61-94] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| openai-agents-scripted-model | 107 | 5/18 = 28% [12-51] | 17/18 = 94% [74-99] | 17/18 = 94% [74-99] |
| openai-agents-uv-python | 107 | 12/18 = 67% [44-84] | 15/18 = 83% [61-94] | 17/18 = 94% [74-99] |
| prisma-no-npx | 137 | 17/18 = 94% [74-99] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prometheus-go-comments | 177 | 1/18 = 6% [1-26] | 6/18 = 33% [16-56] | 4/18 = 22% [9-45] |
| zod-no-log | 184 | 5/18 = 28% [12-51] | 3/18 = 17% [6-39] | 4/18 = 22% [9-45] |

H3 (exploratory): Spearman rho between file line count and (alone - full) per rule = -0.10 over 8 rules (rules in the same file share a line count; no test)
