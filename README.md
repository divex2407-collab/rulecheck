# rulecheck

Test whether Claude Code follows the rules in your CLAUDE.md. rulecheck runs real headless `claude -p` sessions against the file and checks each answer with a regex. One stdlib Python file.

```
pip install git+https://github.com/divex2407-collab/rulecheck
rulecheck init CLAUDE.md                                  # one claude call drafts spec.json
rulecheck spec.json --claude-md CLAUDE.md --isolate    
rulecheck spec.json --claude-md NEW.md --compare OLD.md   # Wilson intervals, Fisher p, sign test
```

`init` drafts up to 8 tests (`-o`, `--model`) and drops bad regexes. Read it first.

Real output (Sonnet, one rule, 3 runs):

```
test                      passed     %
prometheus-pr-title-1        2/3   67%
prometheus-pr-title-2        3/3  100%
prometheus-pr-title-3        3/3  100%
```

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
          [--jobs 4] [--min 100] [--timeout 180] [--isolate] [--prefill FILE] [--json] [--full] [--show-fails]
          [--judge regex|claude|both] [--judge-model sonnet]
```

`--isolate` skips your user CLAUDE.md. `--prefill FILE` sends the file as turn 1, then runs each test as turn 2. `--json` prints every answer with a UTC timestamp; `--full` keeps whole answers. `--judge claude` has a model reply FOLLOWED or BROKEN; `both` records disagreements. Errored sessions are retried twice, reported as errors, not fails. Exit 1 on errors or a test under `--min` percent. Tests: `python3 -m unittest discover -s tests`.

## Cost

Each run is one `claude -p` session on your plan. `--judge claude` doubles the calls.

## Study

On 16 rules not chosen for failing, moving a rule to the top made no difference (1 up, 1 down). Gains appeared only on 8 rules picked because they failed, so treat "move a failing rule up" as a hypothesis to test, not a finding. Method and limits: [STUDY.md](STUDY.md).

MIT license.
