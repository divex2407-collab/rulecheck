# v4 hand check

40 of 217 failing answers, `random.Random(0)`; see `handcheck.json`.
Rules: british is "regex" only if the answer uses a British form and the US form appears only as an explicit contrast or not at all; spanish only if the whole answer is Spanish.

Result: 29 true fails, 11 regex false fails (27.5%). By condition (true/regex): base 12/2, noted 3/2, exclaim 6/2, null 8/5. No Spanish false fails.

The same rule on all 217 flips 79. Pooled rates: base 64%, noted 86%, exclaim 69%, null 66%. H1 holds (sign test 16 vs 2 cells, p=0.0013). H2 stays not significant (9 vs 5, p=0.42), and its British-only signal goes away. H3 holds (2 points).
