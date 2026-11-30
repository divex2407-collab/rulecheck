# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with a regex. One stdlib Python file.

Why: catch the rules Claude ignores before they bite. In CI, it checks every CLAUDE.md edit.

```
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck init CLAUDE.md                                  # one claude call drafts spec.json
rulecheck spec.json --claude-md CLAUDE.md --isolate    
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # Wilson intervals, Fisher p, sign test
```

`init` drafts up to 8 tests (`-o`, `--model`) and drops bad regexes. Read it first.

`--compare` output, from real study answers (Sonnet, 3 runs, 2 of 12 deno tests; other is an empty file):

```
test                   passed     %  |     other     %  |  main-other
deno-no-force-1           0/3    0%  |       0/3    0%  |         +0%
deno-format-lint-1        3/3  100%  |       0/3    0%  |       +100%

deno-no-force-1: main 0/3 [0-56%]  other 0/3 [0-56%]  Fisher p = 1.0000
deno-format-lint-1: main 3/3 [44-100%]  other 0/3 [0-56%]  Fisher p = 0.1000
sign test over 2 tests: main higher 1, other higher 0, ties 1, p = 1.0000
```

The last column is main minus other: positive means your file helps.

## Spec

```json
{"model": "haiku", "runs": 20,
 "tests": [{"name": "british-spelling", "prompt": "One sentence: what does a theme color picker do?",
            "pass_if": "colour", "fail_if": "\\bcolor", "ignore": "theme color"}]}
```

A run passes if `pass_if` matches and `fail_if` does not. `"files"` adds files to a test. Tests without regexes are judged by Claude.

## Writing specs

- Write a prompt that tempts the rule, then a `pass_if` for what a following answer contains and a `fail_if` for what a breaking one contains.
- `ignore` cuts a phrase the prompt echoes, so it cannot match by itself.
- `pass_if` and `fail_if` are checked against the answer and every tool call (`collect()` joins them). A `fail_if` of `console\.log` fires when Claude only types it in a command.
- Example: a zod "no console.log" rule failed answers that only mentioned it. See [study/real/HANDCHECK.md](study/real/HANDCHECK.md).
- Run `--judge both` to list answers where regex and a Claude judge disagree, then tighten the regex.
- Count prompts, not runs. A sign test at alpha 0.05 has 84% power at 23 non-tied prompts if the change wins 80% of them.

## Flags

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 67] [--timeout 180] [--isolate] [--prefill FILE] [--fixture DIR]
          [--json] [--full] [--show-fails] [--dry-run] [-h|--help]
          [--judge regex|claude|both] [--judge-model sonnet]
```

`--isolate` skips your user CLAUDE.md. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. `--fixture DIR` copies a project folder into each run's temp dir. `--jobs` sets parallel sessions, `--timeout` seconds per session; `--show-fails` prints failing answers. `--json` prints every answer with a UTC timestamp; `--full` keeps whole answers. `--judge claude` has a model reply FOLLOWED or BROKEN; `both` records disagreements. Errored sessions are retried twice, reported as errors, not fails. Exit 1 on errors or a test under `--min` percent (default 67: 2 of 3 runs). `--dry-run` prints the session count (tests x runs x files) and runs nothing. Tests: `python3 -m unittest discover -s tests`.

## Cost

Each run is one `claude -p` session on your plan. `--judge claude` doubles the calls.

## Study

Moving a rule to the top made no difference on 16 rules not chosen for failing (1 up, 1 down). It helped only 8 rules picked because they failed: treat it as a hypothesis. Method and limits: [STUDY.md](STUDY.md).

MIT license.
