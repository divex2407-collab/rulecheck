# burial: results re-scored with the claude judge

Judge: `rulecheck.claude_judge` (sonnet) on every saved answer; None verdicts (judge error) count as fail: **0 None of 1296 answers**.
Tests (a) and (c) repeat extend/report.py's pre-registered rule-level sign tests on claude verdicts; (b) is POST HOC, added after seeing the regex results.


## all 24 rules

### (a)+(c) H1: top > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 48 | 15 | 8 | 25 | 0.2100 | |
| pooled | model x prompt | 144 | 29 | 15 | 100 | 0.0488 | +6.2 [+0.5, +13.2] |
| haiku | rule x model | 24 | 9 | 5 | 10 | 0.4239 | |
| haiku | model x prompt | 72 | 16 | 9 | 47 | 0.2295 | +6.9 [-0.9, +16.7] |
| sonnet | rule x model | 24 | 6 | 3 | 15 | 0.5078 | |
| sonnet | model x prompt | 72 | 13 | 6 | 53 | 0.1671 | +5.6 [-0.9, +13.4] |

### (a)+(c) H2: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 48 | 13 | 7 | 28 | 0.2632 | |
| pooled | model x prompt | 144 | 27 | 14 | 103 | 0.0596 | +5.8 [+0.5, +12.0] |
| haiku | rule x model | 24 | 8 | 4 | 12 | 0.3877 | |
| haiku | model x prompt | 72 | 15 | 9 | 48 | 0.3075 | +6.0 [-1.9, +15.3] |
| sonnet | rule x model | 24 | 5 | 3 | 16 | 0.7266 | |
| sonnet | model x prompt | 72 | 12 | 5 | 55 | 0.1435 | +5.6 [-0.5, +13.0] |

Holm over H1/H2 (pooled rule-level p): H1 raw 0.2100 adj 0.4201, H2 raw 0.2632 adj 0.4201

### (b) POST HOC: one unit per rule (two models' rates averaged), exact two-sided sign test

| contrast | rules | higher | lower | ties | p |
|---|---|---|---|---|---|
| top > full | 24 | 9 | 4 | 11 | 0.2668 |
| alone > full | 24 | 8 | 3 | 13 | 0.2266 |

## first 8 rules (selected for low scores, post hoc view)

### (a)+(c) H1: top > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 16 | 11 | 2 | 3 | 0.0225 | |
| pooled | model x prompt | 48 | 21 | 4 | 23 | 0.0009 | +20.1 [+6.9, +34.0] |
| haiku | rule x model | 8 | 7 | 1 | 0 | 0.0703 | |
| haiku | model x prompt | 24 | 14 | 2 | 8 | 0.0042 | +26.4 [+8.3, +44.4] |
| sonnet | rule x model | 8 | 4 | 1 | 3 | 0.3750 | |
| sonnet | model x prompt | 24 | 7 | 2 | 15 | 0.1797 | +13.9 [-2.8, +31.9] |

### (a)+(c) H2: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 16 | 10 | 3 | 3 | 0.0923 | |
| pooled | model x prompt | 48 | 18 | 5 | 25 | 0.0106 | +17.4 [+4.2, +31.3] |
| haiku | rule x model | 8 | 7 | 1 | 0 | 0.0703 | |
| haiku | model x prompt | 24 | 11 | 2 | 11 | 0.0225 | +23.6 [+2.8, +43.1] |
| sonnet | rule x model | 8 | 3 | 2 | 3 | 1.0000 | |
| sonnet | model x prompt | 24 | 7 | 3 | 14 | 0.3438 | +11.1 [-4.2, +29.2] |

Holm over H1/H2 (pooled rule-level p): H1 raw 0.0225 adj 0.0449, H2 raw 0.0923 adj 0.0923

### (b) POST HOC: one unit per rule (two models' rates averaged), exact two-sided sign test

| contrast | rules | higher | lower | ties | p |
|---|---|---|---|---|---|
| top > full | 8 | 6 | 1 | 1 | 0.1250 |
| alone > full | 8 | 6 | 1 | 1 | 0.1250 |

## new 16 rules

### (a)+(c) H1: top > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 32 | 4 | 6 | 22 | 0.7539 | |
| pooled | model x prompt | 96 | 8 | 11 | 77 | 0.6476 | -0.7 [-3.5, +2.1] |
| haiku | rule x model | 16 | 2 | 4 | 10 | 0.6875 | |
| haiku | model x prompt | 48 | 2 | 7 | 39 | 0.1797 | -2.8 [-7.6, +1.4] |
| sonnet | rule x model | 16 | 2 | 2 | 12 | 1.0000 | |
| sonnet | model x prompt | 48 | 6 | 4 | 38 | 0.7539 | +1.4 [-2.1, +6.2] |

### (a)+(c) H2: alone > full

| scope | unit | units | higher | lower | ties | p (exact, two-sided) | pooled diff pts [95% cluster bootstrap CI by rule] |
|---|---|---|---|---|---|---|---|
| pooled | rule x model | 32 | 3 | 4 | 25 | 1.0000 | |
| pooled | model x prompt | 96 | 9 | 9 | 78 | 1.0000 | +0.0 [-3.1, +3.1] |
| haiku | rule x model | 16 | 1 | 3 | 12 | 0.6250 | |
| haiku | model x prompt | 48 | 4 | 7 | 37 | 0.5488 | -2.8 [-7.6, +0.7] |
| sonnet | rule x model | 16 | 2 | 1 | 13 | 1.0000 | |
| sonnet | model x prompt | 48 | 5 | 2 | 41 | 0.4531 | +2.8 [-1.4, +8.3] |

Holm over H1/H2 (pooled rule-level p): H1 raw 0.7539 adj 1.0000, H2 raw 1.0000 adj 1.0000

### (b) POST HOC: one unit per rule (two models' rates averaged), exact two-sided sign test

| contrast | rules | higher | lower | ties | p |
|---|---|---|---|---|---|
| top > full | 16 | 3 | 3 | 10 | 1.0000 |
| alone > full | 16 | 2 | 2 | 12 | 1.0000 |

## (d) regex vs claude agreement (answers where both give the same verdict)

| condition | agree | of | % |
|---|---|---|---|
| full | 381 | 432 | 88% |
| alone | 361 | 432 | 84% |
| top | 366 | 432 | 85% |

## pass rate by condition (claude, both models)

| set | full | alone | top |
|---|---|---|---|
| all 24 rules | 345/432 = 80% [76-83] | 370/432 = 86% [82-89] | 372/432 = 86% [83-89] |
| first 8 rules (selected for low scores, post hoc view) | 82/144 = 57% [49-65] | 107/144 = 74% [67-81] | 111/144 = 77% [70-83] |
| new 16 rules | 263/288 = 91% [87-94] | 263/288 = 91% [87-94] | 261/288 = 91% [87-93] |
