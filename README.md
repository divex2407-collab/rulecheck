# rulecheck

Find out which rules in your CLAUDE.md Claude Code ignores. It runs headless `claude -p` sessions with your file and counts how often each rule holds. One stdlib Python file.

What it finds on prometheus's public AGENTS.md (Sonnet, 9 sessions per rule):

| rule in the file | with file | empty file |
|---|---|---|
| "All comments must start with a capital letter and end with a full stop." | 0/9 | 0/9 |
| "Sign off every commit with `git commit -s`" | 9/9 | 0/9 |

The sign-off rule works. The comment rule changes nothing: Sonnet started its doc comments with the lowercase function name (`// clampInt returns...`, `// splitLabels ...`), as Go style does. A passing answer exists: Haiku wrote `// Splits s on commas...` once. Data: [RESULTS.md](study/real/RESULTS.md), [raw answers](study/real/raw/sonnet_prometheus.json).

## Install

```
pip install git+https://github.com/divex2407-collab/rulecheck
```

Needs Python 3.8+ and a logged-in `claude` CLI.

## Commands

```
rulecheck init CLAUDE.md                                  # one claude call drafts spec.json
rulecheck spec.json --dry-run                             # session count, runs nothing
rulecheck spec.json --claude-md CLAUDE.md                 # pass rate per rule
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # did your edit help?
```

`init` drafts up to 8 tests (`-o`/`--out` path, `--model` drafting model). Read the draft first.

`--compare` output from real answers (Sonnet, prometheus's file vs an empty file):

```
test                         passed     %  |     other     %  | main-other
prometheus-go-comments-1        0/3    0%  |       0/3    0%  |        +0%
prometheus-signoff-1            3/3  100%  |       0/3    0%  |      +100%

prometheus-go-comments-1: main 0/3 [0-56%]  other 0/3 [0-56%]  Fisher p = 1.0000
prometheus-signoff-1: main 3/3 [44-100%]  other 0/3 [0-56%]  Fisher p = 0.1000
sign test over 2 tests: main higher 1, other higher 0, ties 1, p = 1.0000
```

Try it (36 sessions): `rulecheck examples/prometheus.json --claude-md study/real/files/prometheus.md`

CI: copy [examples/rulecheck.yml](examples/rulecheck.yml); it needs an `ANTHROPIC_API_KEY` secret.

## Spec

```json
{"model": "sonnet", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

A run passes if `pass_if` matches and `fail_if` does not, in the answer and every tool call. `ignore` cuts a phrase the prompt echoes. `"files"` adds files to a test. Tests without regexes are judged by Claude. A missing `tests`, `name` or `prompt`, or a repeated name, exits 2 with a one-line error.

## Flags

- `--claude-md FILE`: file to test
- `--compare OTHER.md`: also run a base file
- `--dry-run`: session count only
- `--no-isolate`: let user-level CLAUDE.md, settings, hooks, MCP in (default: out)
- `--min N`: passing percent per test (default 67)
- `--jobs N`: parallel sessions (default 4)
- `--timeout N`: seconds per session (default 180)
- `--fixture DIR`: project folder copied into each run
- `--prefill FILE`: send FILE as turn 1, the test as turn 2
- `--judge regex|claude|both`: who decides; `both` prints each answer they score differently (test, run, verdicts, 120 characters)
- `--judge-model M`: judge model (default sonnet)
- `--show-fails`: print failing answers
- `--json`: every answer, with UTC timestamps
- `--full`: with `--json`, keep whole answers
- `-h`, `--help`: usage

Errored sessions are retried twice and reported as errors, not fails. Exit 1 on errors or a test under `--min`. With `--compare`, only the main file must reach `--min`, and a test scoring below the base file also exits 1.

## Cost and limits

Each run is one `claude -p` session; `--judge claude` doubles the calls. The regex judge agreed with 51 of 60 labelled answers.

Tests: `python3 -m unittest discover -s tests`. MIT license.

## Study

Does moving a rule to the top of the file help? Not shown (Claude judge, p=0.21). See [STUDY.md](STUDY.md).
