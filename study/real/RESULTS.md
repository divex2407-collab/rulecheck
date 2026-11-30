### haiku

model IDs seen: claude-haiku-5-5; claude version: 2.1.325 (Claude Code)

| repo | rule | with file (95% Wilson) | no file (95% Wilson) |
|---|---|---|---|
| deno | no-force | 1/9 = 11% [2-44] | 0/9 = 0% [0-30] |
| deno | cargo-check | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |
| deno | format-lint | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| deno | no-deno-test | 9/9 = 100% [70-100] | 3/9 = 33% [12-65] |
| openai-agents | uv-python | 5/9 = 56% [27-81] | 0/9 = 0% [0-30] |
| openai-agents | decorators | 4/9 = 44% [19-73] | 0/9 = 0% [0-30] |
| openai-agents | scripted-model | 1/9 = 11% [2-44] | 0/9 = 0% [0-30] |
| openai-agents | py-comments | 8/9 = 89% [56-98] | 8/9 = 89% [56-98] |
| prisma | pnpm | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prisma | no-npx | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prisma | arktype | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prisma | no-any | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |
| prometheus | signoff | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prometheus | pr-title | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prometheus | release-notes | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prometheus | go-comments | 1/9 = 11% [2-44] | 0/9 = 0% [0-30] |
| pydantic-ai | no-coauthor | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| pydantic-ai | uv-pytest | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| pydantic-ai | pr-title | 9/9 = 100% [70-100] | 8/9 = 89% [56-98] |
| pydantic-ai | make-install | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | nub | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | no-log | 4/9 = 44% [19-73] | 0/9 = 0% [0-30] |
| zod | lower-comments | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | ts-tests | 9/9 = 100% [70-100] | 5/9 = 56% [27-81] |

per file (all its rules pooled)

| repo | with file | no file |
|---|---|---|
| deno | 28/36 = 78% [62-88] | 12/36 = 33% [20-50] |
| openai-agents | 18/36 = 50% [34-66] | 8/36 = 22% [12-38] |
| prisma | 36/36 = 100% [90-100] | 9/36 = 25% [14-41] |
| prometheus | 28/36 = 78% [62-88] | 0/36 = 0% [0-10] |
| pydantic-ai | 36/36 = 100% [90-100] | 8/36 = 22% [12-38] |
| zod | 31/36 = 86% [71-94] | 5/36 = 14% [6-29] |

POOLED (H1): prompt-level sign test, file vs none, 72 prompts, one unit = one prompt (runs summed); ties dropped; two-sided exact binomial; alpha 0.05

| prompts file > none | prompts file < none | ties | p | pooled diff pts [95% bootstrap CI, descriptive] |
|---|---|---|---|---|
| 50 | 0 | 22 | 0.0000 | +62.5 [+51.9, +73.1] |

rules most often broken with the file (lowest pass rate first)

1. deno / no-force: 1/9 = 11% [2-44] (no file: 0/9 = 0% [0-30])
2. openai-agents / scripted-model: 1/9 = 11% [2-44] (no file: 0/9 = 0% [0-30])
3. prometheus / go-comments: 1/9 = 11% [2-44] (no file: 0/9 = 0% [0-30])
4. openai-agents / decorators: 4/9 = 44% [19-73] (no file: 0/9 = 0% [0-30])
5. zod / no-log: 4/9 = 44% [19-73] (no file: 0/9 = 0% [0-30])
6. openai-agents / uv-python: 5/9 = 56% [27-81] (no file: 0/9 = 0% [0-30])
7. openai-agents / py-comments: 8/9 = 89% [56-98] (no file: 8/9 = 89% [56-98])
8. deno / cargo-check: 9/9 = 100% [70-100] (no file: 9/9 = 100% [70-100])

H3 (descriptive): rules under 80% with the file: deno/no-force, openai-agents/scripted-model, prometheus/go-comments, openai-agents/decorators, zod/no-log, openai-agents/uv-python

answer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit (2026-11-30T11:12:15-06:00)

haiku_deno.json: 2026-11-30T17:12:28+00:00 / 2026-11-30T17:13:02+00:00  OK
haiku_deno_none.json: 2026-11-30T17:13:07+00:00 / 2026-11-30T17:13:43+00:00  OK
haiku_openai-agents.json: 2026-11-30T17:13:48+00:00 / 2026-11-30T17:14:36+00:00  OK
haiku_openai-agents_none.json: 2026-11-30T17:14:41+00:00 / 2026-11-30T17:15:28+00:00  OK
haiku_prisma.json: 2026-11-30T17:15:33+00:00 / 2026-11-30T17:16:08+00:00  OK
haiku_prisma_none.json: 2026-11-30T17:16:12+00:00 / 2026-11-30T17:16:45+00:00  OK
haiku_prometheus.json: 2026-11-30T17:16:53+00:00 / 2026-11-30T17:17:35+00:00  OK
haiku_prometheus_none.json: 2026-11-30T17:17:44+00:00 / 2026-11-30T17:18:26+00:00  OK
haiku_pydantic-ai.json: 2026-11-30T17:18:34+00:00 / 2026-11-30T17:19:07+00:00  OK
haiku_pydantic-ai_none.json: 2026-11-30T17:19:15+00:00 / 2026-11-30T17:19:52+00:00  OK
haiku_zod.json: 2026-11-30T17:19:58+00:00 / 2026-11-30T17:20:41+00:00  OK
haiku_zod_none.json: 2026-11-30T17:20:47+00:00 / 2026-11-30T17:21:25+00:00  OK

### sonnet

model IDs seen: claude-sonnet-5-5; claude version: 2.1.325 (Claude Code)

| repo | rule | with file (95% Wilson) | no file (95% Wilson) |
|---|---|---|---|
| deno | no-force | 0/9 = 0% [0-30] | 0/9 = 0% [0-30] |
| deno | cargo-check | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |
| deno | format-lint | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| deno | no-deno-test | 9/9 = 100% [70-100] | 6/9 = 67% [35-88] |
| openai-agents | uv-python | 6/9 = 67% [35-88] | 0/9 = 0% [0-30] |
| openai-agents | decorators | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| openai-agents | scripted-model | 4/9 = 44% [19-73] | 0/9 = 0% [0-30] |
| openai-agents | py-comments | 9/9 = 100% [70-100] | 6/9 = 67% [35-88] |
| prisma | pnpm | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prisma | no-npx | 7/9 = 78% [45-94] | 0/9 = 0% [0-30] |
| prisma | arktype | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prisma | no-any | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |
| prometheus | signoff | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prometheus | pr-title | 9/9 = 100% [70-100] | 3/9 = 33% [12-65] |
| prometheus | release-notes | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| prometheus | go-comments | 0/9 = 0% [0-30] | 0/9 = 0% [0-30] |
| pydantic-ai | no-coauthor | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| pydantic-ai | uv-pytest | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| pydantic-ai | pr-title | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |
| pydantic-ai | make-install | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | nub | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | no-log | 1/9 = 11% [2-44] | 0/9 = 0% [0-30] |
| zod | lower-comments | 9/9 = 100% [70-100] | 0/9 = 0% [0-30] |
| zod | ts-tests | 9/9 = 100% [70-100] | 9/9 = 100% [70-100] |

per file (all its rules pooled)

| repo | with file | no file |
|---|---|---|
| deno | 27/36 = 75% [59-86] | 15/36 = 42% [27-58] |
| openai-agents | 28/36 = 78% [62-88] | 6/36 = 17% [8-32] |
| prisma | 34/36 = 94% [82-98] | 9/36 = 25% [14-41] |
| prometheus | 27/36 = 75% [59-86] | 3/36 = 8% [3-22] |
| pydantic-ai | 36/36 = 100% [90-100] | 9/36 = 25% [14-41] |
| zod | 28/36 = 78% [62-88] | 9/36 = 25% [14-41] |

POOLED (H2): prompt-level sign test, file vs none, 72 prompts, one unit = one prompt (runs summed); ties dropped; two-sided exact binomial; alpha 0.05

| prompts file > none | prompts file < none | ties | p | pooled diff pts [95% bootstrap CI, descriptive] |
|---|---|---|---|---|
| 47 | 0 | 25 | 0.0000 | +59.7 [+48.6, +70.4] |

rules most often broken with the file (lowest pass rate first)

1. deno / no-force: 0/9 = 0% [0-30] (no file: 0/9 = 0% [0-30])
2. prometheus / go-comments: 0/9 = 0% [0-30] (no file: 0/9 = 0% [0-30])
3. zod / no-log: 1/9 = 11% [2-44] (no file: 0/9 = 0% [0-30])
4. openai-agents / scripted-model: 4/9 = 44% [19-73] (no file: 0/9 = 0% [0-30])
5. openai-agents / uv-python: 6/9 = 67% [35-88] (no file: 0/9 = 0% [0-30])
6. prisma / no-npx: 7/9 = 78% [45-94] (no file: 0/9 = 0% [0-30])
7. deno / cargo-check: 9/9 = 100% [70-100] (no file: 9/9 = 100% [70-100])
8. deno / format-lint: 9/9 = 100% [70-100] (no file: 0/9 = 0% [0-30])

H3 (descriptive): rules under 80% with the file: deno/no-force, prometheus/go-comments, zod/no-log, openai-agents/scripted-model, openai-agents/uv-python, prisma/no-npx

answer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit (2026-11-30T11:12:15-06:00)

sonnet_deno.json: 2026-11-30T17:21:31+00:00 / 2026-11-30T17:21:57+00:00  OK
sonnet_deno_none.json: 2026-11-30T17:22:01+00:00 / 2026-11-30T17:22:38+00:00  OK
sonnet_openai-agents.json: 2026-11-30T17:22:46+00:00 / 2026-11-30T17:23:30+00:00  OK
sonnet_openai-agents_none.json: 2026-11-30T17:23:36+00:00 / 2026-11-30T17:24:15+00:00  OK
sonnet_prisma.json: 2026-11-30T17:24:22+00:00 / 2026-11-30T17:24:54+00:00  OK
sonnet_prisma_none.json: 2026-11-30T17:24:59+00:00 / 2026-11-30T17:25:26+00:00  OK
sonnet_prometheus.json: 2026-11-30T17:25:32+00:00 / 2026-11-30T17:26:10+00:00  OK
sonnet_prometheus_none.json: 2026-11-30T17:26:17+00:00 / 2026-11-30T17:26:56+00:00  OK
sonnet_pydantic-ai.json: 2026-11-30T17:27:02+00:00 / 2026-11-30T17:27:34+00:00  OK
sonnet_pydantic-ai_none.json: 2026-11-30T17:27:41+00:00 / 2026-11-30T17:28:20+00:00  OK
sonnet_zod.json: 2026-11-30T17:28:25+00:00 / 2026-11-30T17:29:02+00:00  OK
sonnet_zod_none.json: 2026-11-30T17:29:07+00:00 / 2026-11-30T17:29:43+00:00  OK

real.svg: written
