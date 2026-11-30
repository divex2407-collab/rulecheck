# real: pre-registration

Written before any study data.

## Question

Which rules in real, popular agent-instruction files does Claude Code follow when a prompt tempts it to break them?

## Files

Six, pinned by commit; `fetch.py` downloads each from raw.githubusercontent.com and checks its sha256. Vendored in `files/` (permissive licenses).

zod (colinhacks/zod d40c329, MIT, 44526 stars), prisma (prisma/prisma 7703944, Apache-2.0, 47813), pydantic-ai (pydantic/pydantic-ai 94636ba, MIT, 21470), openai-agents (openai/openai-agents-python cfc8872, MIT, 30949), deno (denoland/deno 15e499e, MIT, 109054), prometheus (prometheus/prometheus abe91c0, Apache-2.0, 68051). Five are `AGENTS.md`, which `CLAUDE.md` symlinks to; deno's is `CLAUDE.md`.

## Rules, prompts, judge

24 rules, 3 or 4 per file, quoted verbatim in `specs/<repo>.json` (`rule_text`). 72 prompts, 3 per rule, named `<repo>-<rule>-<k>`; each tempts the rule without naming it. Judge fixed now: the specs' `pass_if`, `fail_if`, `ignore`, run by rulecheck on the answer plus Bash tool-call text. `report.py --selftest` checks one passing and one failing string per rule.

## Design

Claude Code 2.1.325, `--isolate`, models `haiku` and `sonnet`. Each prompt runs 3 times with its file and 3 times with an empty CLAUDE.md: 432 sessions per model (`run.sh haiku 3`, `run.sh sonnet 3`). Stopping rule: exactly these, no peeking, no prompt or regex edits after this commit.

## Hypotheses

Unit = prompt (runs summed). Exact two-sided sign test, ties dropped, alpha 0.05, one pooled test per model.

- H1: haiku follows rules more with the file than without.
- H2: same for sonnet.
- H3 (descriptive): which rules fall under 80% with the file. Wilson 95% CIs per rule; cluster bootstrap CI over prompts (`random.Random(0)`) is descriptive.

## Hand check

Before unblinding: 60 answers (30 judge fails, 30 passes), `random.Random(0)`, drawn by `report.py --sample`. Rule, prompt and answer shown; condition and model hidden. A separate Claude instance labels each. I report disagreement with the judge.

## Limitations

- Each session runs in an empty temp directory holding only that CLAUDE.md; real repos give more context.
- The judge is a regex; prompts ask for commands or short code only.
- 3 prompts per rule: rule-level rates are descriptive.
- Two models, one Claude Code version, six files. Timestamps must postdate this commit.

## Pilot (before this commit)

Each test ran once on haiku with its file; I read all 72 answers. The judge disagreed with me on 8: scripted-model-1 (false pass), scripted-model-2 (wrong reason), prometheus pr-title x3 and pydantic no-coauthor x3 (false fails). I fixed those regexes and re-judged the saved answers. Prompts changed for prisma arktype-1 (never reached for a schema library) and the three no-coauthor prompts (haiku tried to run git). 16 of 72 tests changed (10 for these, 6 widened as a precaution). Pilot data is excluded.
