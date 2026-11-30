# v5 hand check

40 random failing answers (`random.Random(0)`), condition labels stripped. A separate Claude Sonnet instance labelled each as a true fail or a false fail, then the labels were unblinded. An opening "Noted." or "Sure." could still reveal the condition, so this is not a blind check. Only fails were sampled, so it finds false fails but not false passes. See `handcheck.json`.

Result: 38 true fails, 2 false fails. One was a base Spanish answer ("Hay siete continentes...") that was in Spanish. One was a `nine` British answer ("mould (US: mold)") with the US form only as a contrast. Failing answers sampled by condition: base 12, nine 12, sure 8, noted 8.

Two false fails in 40 is 5%, and neither is in an opener condition. The judge looks sound on fails, and its errors do not favour "Noted." or "Sure.". I did not re-score the other failures.
