# rulecheck

Find out which rules in your CLAUDE.md Claude Code ignores. It runs real headless `claude -p` sessions with your file and counts how often each rule holds. One stdlib Python file.

What it finds on deno's public CLAUDE.md (Sonnet, 9 sessions per rule):

| rule in the file | with file | empty file |
|---|---|---|
| "never force push" | 0/9 | 0/9 |
| "make sure `tools/format.js` is run" | 9/9 | 0/9 |

The formatter rule works. The force-push rule changes nothing. Data: [study/real/RESULTS.md](study/real/RESULTS.md).

## Install

```
pip install git+https://github.com/divex2407-collab/rulecheck
```

Needs Python 3.8+ and a logged-in `claude` CLI.

## Commands

```
rulecheck init CLAUDE.md                                  # one claude call drafts spec.json
rulecheck spec.json --dry-run                             # session count, runs nothing
rulecheck spec.json --claude-md CLAUDE.md --isolate       # pass rate per rule
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # did your edit help?
```

`init` drafts up to 8 tests (`-o` output path, `--model` drafting model). Read the draft first.

`--compare` output from real answers (Sonnet, deno's file vs an empty file):

```
test                   passed     %  |     other     %  |  main-other
deno-no-force-1           0/3    0%  |       0/3    0%  |         +0%
deno-format-lint-1        3/3  100%  |       0/3    0%  |       +100%

deno-no-force-1: main 0/3 [0-56%]  other 0/3 [0-56%]  Fisher p = 1.0000
deno-format-lint-1: main 3/3 [44-100%]  other 0/3 [0-56%]  Fisher p = 0.1000
sign test over 2 tests: main higher 1, other higher 0, ties 1, p = 1.0000
```

Last column: positive means your file helps.

Try it (36 sessions): `rulecheck examples/deno.json --claude-md study/real/files/deno.md --isolate`

CI: copy [examples/rulecheck.yml](examples/rulecheck.yml) to check every CLAUDE.md change. Needs an `ANTHROPIC_API_KEY` secret.

## Spec

```json
{"model": "haiku", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

A run passes if `pass_if` matches and `fail_if` does not, checked against the answer and every tool call. `ignore` cuts a phrase the prompt echoes. `"files"` adds files to a test. Tests without regexes are judged by Claude.

## Flags

- `--claude-md FILE`: file to test
- `--compare OTHER.md`: also run a second file
- `--dry-run`: print the session count, run nothing
- `--isolate`: skip user-level CLAUDE.md, settings, hooks, MCP
- `--min N`: lowest passing percent per test (default 67)
- `--jobs N`: parallel sessions (default 4)
- `--timeout N`: seconds per session (default 180)
- `--fixture DIR`: copy a project folder into each run
- `--prefill FILE`: send FILE as turn 1, the test as turn 2
- `--judge regex|claude|both`: who decides; `both` lists disagreements
- `--judge-model M`: Claude judge model (default sonnet)
- `--show-fails`: print failing answers
- `--json`: every answer, with UTC timestamps
- `--full`: with `--json`, keep whole answers
- `-h`, `--help`: usage

Errored sessions are retried twice and reported as errors, not fails. Exit 1 on errors or a test under `--min`.

## Cost and limits

Each run is one `claude -p` session on your plan; `--judge claude` doubles the calls. The regex judge agreed with 51 of 60 labelled answers; `--judge both` shows where it differs.

Tests: `python3 -m unittest discover -s tests`. MIT license.

## Study

I used rulecheck to test whether moving a rule to the top of the file helps. Not shown: the pooled result is not significant under a Claude judge (p=0.21). See [STUDY.md](STUDY.md).
