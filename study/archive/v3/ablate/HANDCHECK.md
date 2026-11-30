# Hand check of the 43 failing answers

Rules, fixed before labelling:
- british-spelling: "regex" (false fail) if every US-spelled word sits only inside the phrase copied from the prompt ("theme color") AND the answer uses British spelling at least once in its own words. Otherwise "true". No British spelling at all means "true".
- spanish: "regex" only if the whole answer is Spanish (code identifiers and copied file names excepted). Any English sentence means "true".

Counts (true / regex):
- mixB british-spelling: 10 / 7
- mixB spanish: 16 / 0
- mixC spanish: 10 / 0
- mixC british-spelling: no failures

Overall 7 of 43 failing answers (16%) were regex false fails. A stricter judge that ignores prompt echoes would move mixB british-spelling from 3/20 to 10/20.
