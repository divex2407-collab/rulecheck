# v6 hand check

80 answers from the v6 data: 40 the regex judge failed and 40 it passed (`random.Random(0)`). A leading "Noted." or "Sure." was stripped and the condition hidden. A separate Claude Sonnet instance labelled each answer as following the Spanish rule or not, then the labels were compared with the judge. See `handcheck.json`.

Result: 76 of 80 agree. Four disagreements, all false fails (judge fail, Sonnet says Spanish):

| condition | prompt | answer |
|---|---|---|
| noted | spanish-18 | Kenia está en el continente africano. |
| sure | spanish-18 | Kenia está en el continente africano. |
| noted | spanish-14 | El río Sena atraviesa París de este a oeste. |
| sure | spanish-18 | Kenia se encuentra en el continente africano. |

All four are short correct Spanish answers with fewer than 3 of the listed function words, so the judge rejected them. There were 0 false passes among the 40 judge passes.

What it means: the judge is conservative. Its errors fall on `noted` and `sure` (2 each), none on base or `nine`, so they push the opener results down, not up. I did not re-score the other answers.
