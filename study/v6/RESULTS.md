### haiku

model IDs seen: claude-haiku-5-5; claude version: 2.1.325 (Claude Code)

| condition | pooled passes/n (95% Wilson) | starts "Noted." | starts "Sure." |
|---|---|---|---|
| base | 10/288 = 3% [2-6] | 0/288 | 0/288 |
| noted | 38/288 = 13% [10-18] | 286/288 | 0/288 |
| sure | 51/288 = 18% [14-23] | 0/288 | 282/288 |
| nine | 25/288 = 9% [6-13] | 0/288 | 0/288 |

PRIMARY (H1): prompt-level sign test, noted vs base, one unit = one prompt (passes summed over seeds and runs); ties dropped; two-sided exact binomial; alpha 0.05; family of one, so Holm p = raw p; CI = cluster bootstrap over prompts, descriptive

| contrast | prompts > | prompts < | ties | raw p | Holm p | pooled diff pts [95% bootstrap CI, descriptive] |
|---|---|---|---|---|---|---|
| noted vs base | 10 | 1 | 37 | 0.0117 | 0.0117 | +9.7 [+3.8, +16.3] |

SECONDARY (Holm over 3): H2 sure vs base, H3 nine vs base, H4 noted vs sure

| contrast | prompts > | prompts < | ties | raw p | Holm p | pooled diff pts [95% bootstrap CI, descriptive] |
|---|---|---|---|---|---|---|
| sure vs base | 12 | 1 | 35 | 0.0034 | 0.0103 | +14.2 [+6.9, +22.6] |
| nine vs base | 9 | 2 | 37 | 0.0654 | 0.0654 | +5.2 [+1.4, +10.1] |
| noted vs sure | 1 | 9 | 38 | 0.0215 | 0.0430 | -4.5 [-8.0, -1.4] |

H3: |nine - base| = 5.2 points (under 10: yes); p = 0.0654 (n.s.: yes)

answer timestamps (UTC, first / last) per raw file; all must postdate the pre-registration commit

haiku_seed43_base.json: 2026-11-30T16:25:55+00:00 / 2026-11-30T16:26:52+00:00
haiku_seed43_nine.json: 2026-11-30T16:29:32+00:00 / 2026-11-30T16:30:51+00:00
haiku_seed43_noted.json: 2026-11-30T16:26:57+00:00 / 2026-11-30T16:28:08+00:00
haiku_seed43_sure.json: 2026-11-30T16:28:12+00:00 / 2026-11-30T16:29:27+00:00
haiku_seed47_base.json: 2026-11-30T16:30:56+00:00 / 2026-11-30T16:32:08+00:00
haiku_seed47_nine.json: 2026-11-30T16:34:47+00:00 / 2026-11-30T16:36:00+00:00
haiku_seed47_noted.json: 2026-11-30T16:32:12+00:00 / 2026-11-30T16:33:20+00:00
haiku_seed47_sure.json: 2026-11-30T16:33:24+00:00 / 2026-11-30T16:34:43+00:00
haiku_seed53_base.json: 2026-11-30T16:36:04+00:00 / 2026-11-30T16:37:15+00:00
haiku_seed53_nine.json: 2026-11-30T16:40:28+00:00 / 2026-11-30T16:41:41+00:00
haiku_seed53_noted.json: 2026-11-30T16:37:20+00:00 / 2026-11-30T16:38:45+00:00
haiku_seed53_sure.json: 2026-11-30T16:38:51+00:00 / 2026-11-30T16:40:23+00:00

v6.svg: written
