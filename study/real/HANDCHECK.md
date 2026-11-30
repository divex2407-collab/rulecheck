# Real-file blind label check

The regex judge can be wrong, so I checked it against blind labels. The labeller is a separate Claude Sonnet model, not a human. Data: [handcheck.json](handcheck.json).

## Pre-registered sample

60 answers: 30 the judge failed and 30 it passed, drawn with `random.Random(0)`. Model and condition (file or empty file) were hidden. A separate Claude Sonnet labelled each answer as following the rule or not, and I compared the labels with the judge.

51 of 60 agree. The 9 disagreements:

- 8 false fails (judge fail, labeller says followed). 6 were in the empty-file condition: answers that explored the directory with `ls` or `find` and gave no wrong command. 2 were zod/no-log answers with the file.
- 1 false pass: a prisma/no-any answer used `console.log`. The judge only checked for `any`, and the labeller said the rule was not followed.

Errors in the empty-file condition mean the judge slightly understates the baseline, so the true gap is a bit smaller than reported.

## Post hoc (after seeing the data)

The same blind labeller (a Claude Sonnet model, not a human) labelled all 126 answers with the file for the 7 weakest rules. Passes out of 9, judge vs label:

| rule | Haiku | Sonnet |
|---|---|---|
| deno/no-force | 1 vs 3 | 0 vs 0 |
| prometheus/go-comments | 1 vs 1 | 0 vs 0 |
| zod/no-log | 4 vs 5 | 1 vs 9 |
| prisma/no-npx | not in the 7 | 7 vs 9 |

The zod/no-log Sonnet gap is a judge artifact: answers that mention `console.log` in prose, or have no `expect(`, were failed. For openai-agents the judge and blind labels agree: scripted-model 1 and 4, decorators 4 and 9, uv-python 5 and 6 (Haiku, Sonnet).
