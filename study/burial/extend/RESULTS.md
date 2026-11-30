# burial extend: results

Primary judge: the regex judge (`pass_if` / `fail_if`, unchanged from study/real). Pre-registered in PREREGISTER.md.

haiku: model IDs claude-haiku-5-5; claude version 2.1.325 (Claude Code)
sonnet: model IDs claude-sonnet-5-5; claude version 2.1.325 (Claude Code)

## PRIMARY: all 24 rules (8 original + 16 new)

### H1: top > full (primary)

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 48 | 11 | 2 | 35 | 0.0225 | |
| pooled | model x prompt | 144 | 21 | 4 | 119 | 0.0009 | +7.4 [+0.0, +16.0] |
| haiku | rule x model | 24 | 7 | 2 | 15 | 0.1797 | |
| haiku | model x prompt | 72 | 15 | 4 | 53 | 0.0192 | +8.8 [-2.8, +20.8] |
| sonnet | rule x model | 24 | 4 | 0 | 20 | 0.1250 | |
| sonnet | model x prompt | 72 | 6 | 0 | 66 | 0.0312 | +6.0 [+0.9, +14.4] |

### H2: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 48 | 9 | 7 | 32 | 0.8036 | |
| pooled | model x prompt | 144 | 18 | 14 | 112 | 0.5966 | +2.1 [-6.2, +11.6] |
| haiku | rule x model | 24 | 6 | 5 | 13 | 1.0000 | |
| haiku | model x prompt | 72 | 13 | 10 | 49 | 0.6776 | +1.4 [-11.6, +14.4] |
| sonnet | rule x model | 24 | 3 | 2 | 19 | 1.0000 | |
| sonnet | model x prompt | 72 | 5 | 4 | 63 | 1.0000 | +2.8 [-4.2, +12.0] |

Holm over H1/H2 (pooled rule-level p): H1 raw 0.0225 adj 0.0449, H2 raw 0.8036 adj 0.8036; reject at alpha 0.05: H1 yes, H2 no

## the 16 new (unselected) rules alone

### new 16: top > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 32 | 1 | 1 | 30 | 1.0000 | |
| pooled | model x prompt | 96 | 1 | 3 | 92 | 0.6250 | -2.1 [-7.3, +1.0] |
| haiku | rule x model | 16 | 0 | 1 | 15 | 1.0000 | |
| haiku | model x prompt | 48 | 0 | 3 | 45 | 0.2500 | -4.9 [-14.6, +0.0] |
| sonnet | rule x model | 16 | 1 | 0 | 15 | 1.0000 | |
| sonnet | model x prompt | 48 | 1 | 0 | 47 | 1.0000 | +0.7 [+0.0, +2.1] |

### new 16: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 32 | 1 | 5 | 26 | 0.2188 | |
| pooled | model x prompt | 96 | 1 | 11 | 84 | 0.0063 | -7.3 [-16.7, -0.3] |
| haiku | rule x model | 16 | 0 | 4 | 12 | 0.1250 | |
| haiku | model x prompt | 48 | 0 | 8 | 40 | 0.0078 | -12.5 [-27.8, -1.4] |
| sonnet | rule x model | 16 | 1 | 1 | 14 | 1.0000 | |
| sonnet | model x prompt | 48 | 1 | 3 | 44 | 0.6250 | -2.1 [-8.3, +2.1] |

## the original 8 rules alone (post hoc: selected for scoring under 100%, rule-level view of already-seen data)

### original 8: top > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 16 | 10 | 1 | 5 | 0.0117 | |
| pooled | model x prompt | 48 | 20 | 1 | 27 | 0.0000 | +26.4 [+12.5, +42.4] |
| haiku | rule x model | 8 | 7 | 1 | 0 | 0.0703 | |
| haiku | model x prompt | 24 | 15 | 1 | 8 | 0.0005 | +36.1 [+18.1, +55.6] |
| sonnet | rule x model | 8 | 3 | 0 | 5 | 0.2500 | |
| sonnet | model x prompt | 24 | 5 | 0 | 19 | 0.0625 | +16.7 [+2.8, +36.1] |

### original 8: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 16 | 8 | 2 | 6 | 0.1094 | |
| pooled | model x prompt | 48 | 17 | 3 | 28 | 0.0026 | +20.8 [+7.6, +36.1] |
| haiku | rule x model | 8 | 6 | 1 | 1 | 0.1250 | |
| haiku | model x prompt | 24 | 13 | 2 | 9 | 0.0074 | +29.2 [+9.7, +47.2] |
| sonnet | rule x model | 8 | 2 | 1 | 5 | 1.0000 | |
| sonnet | model x prompt | 24 | 4 | 1 | 19 | 0.3750 | +12.5 [-2.8, +33.3] |

## per rule (both models pooled; 95% Wilson), sorted by full

| rule | set | full | alone | top |
|---|---|---|---|---|
| deno-no-force | original | 0/18 = 0% [0-18] | 5/18 = 28% [12-51] | 9/18 = 50% [29-71] |
| prometheus-go-comments | original | 1/18 = 6% [1-26] | 6/18 = 33% [16-56] | 4/18 = 22% [9-45] |
| openai-agents-scripted-model | original | 5/18 = 28% [12-51] | 17/18 = 94% [74-99] | 17/18 = 94% [74-99] |
| zod-no-log | original | 5/18 = 28% [12-51] | 3/18 = 17% [6-39] | 4/18 = 22% [9-45] |
| openai-agents-decorators | original | 12/18 = 67% [44-84] | 15/18 = 83% [61-94] | 18/18 = 100% [82-100] |
| openai-agents-uv-python | original | 12/18 = 67% [44-84] | 15/18 = 83% [61-94] | 17/18 = 94% [74-99] |
| openai-agents-py-comments | original | 15/18 = 83% [61-94] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prisma-no-npx | original | 17/18 = 94% [74-99] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prometheus-pr-title | new | 17/18 = 94% [74-99] | 16/18 = 89% [67-97] | 18/18 = 100% [82-100] |
| deno-cargo-check | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| deno-format-lint | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| deno-no-deno-test | new | 18/18 = 100% [82-100] | 7/18 = 39% [20-61] | 18/18 = 100% [82-100] |
| prisma-arktype | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prisma-no-any | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prisma-pnpm | new | 18/18 = 100% [82-100] | 17/18 = 94% [74-99] | 18/18 = 100% [82-100] |
| prometheus-release-notes | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| prometheus-signoff | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| pydantic-ai-make-install | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| pydantic-ai-no-coauthor | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| pydantic-ai-pr-title | new | 18/18 = 100% [82-100] | 10/18 = 56% [34-75] | 11/18 = 61% [39-80] |
| pydantic-ai-uv-pytest | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| zod-lower-comments | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| zod-nub | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
| zod-ts-tests | new | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] | 18/18 = 100% [82-100] |
