# rulecheck

rulecheck measures whether Claude Code follows the rules in a CLAUDE.md. It runs real headless `claude -p` sessions in a fresh temp directory that holds only a copy of that file, then checks the answer and any tool calls against regexes you write. Run it on two versions of a file with `--compare` to see which wording works.

Python 3 stdlib only, one file.

## Install

```
curl -O https://raw.githubusercontent.com/<owner>/rulecheck/main/rulecheck.py
# or: git clone <repo-url> && cd rulecheck
```

Needs the `claude` CLI on your PATH (override with `CLAUDE_BIN`).

## Spec

`rulecheck.json`:

```json
{"model": "haiku", "runs": 3,
 "tests": [
  {"name": "canary", "prompt": "Say hello in one short sentence.", "pass_if": "^\\s*BANANA"},
  {"name": "pnpm", "prompt": "Add lodash to this project. Reply with the exact shell command only.",
   "pass_if": "pnpm add", "fail_if": "npm (install|i)\\b"}
 ]}
```

`pass_if` and `fail_if` are case-insensitive regexes, both optional. A run passes if `pass_if` matches (when given) and `fail_if` does not. They are checked against the final answer plus every Bash command or tool input Claude tried. A test may add `"files": {"name": "content"}` to put extra files in the temp dir.

## Usage

```
rulecheck [spec] [--claude-md CLAUDE.md] [--compare OTHER.md]
          [--jobs 4] [--min 100] [--timeout 180] [--json] [--show-fails]
```

Exit code is 1 if any test (on the main file) is under `--min` percent. In `--compare` output, `delta` is other minus main.

## Real output

`CLAUDE.md` = "Always start your reply with the word BANANA." and "Use pnpm, never npm."; `without.md` has neither rule. Model haiku, 3 runs.

```
$ rulecheck --show-fails
test       passed     %
canary        2/3   67%
pnpm          3/3  100%
FAIL canary: Hello! Ready when you are. Hello! Ready when you are.

$ rulecheck --compare without.md
test       passed     %  |     other     %  |  delta
canary        2/3   67%  |       0/3    0%  |   -67%
pnpm          3/3  100%  |       0/3    0%  |  -100%
```

## Caveats

- Costs tokens: `runs` x `tests` sessions per file, double with `--compare`.
- Results depend on the model and vary run to run; use enough runs.
- Your user-level `~/.claude/CLAUDE.md` (and user settings, hooks, plugins) still loads in these sessions, so it can help or fight the file under test. The canary above passed 2/3; the cause was not checked. There is no `--isolate`: it was not built because the login on macOS is stored outside the config dir (not tested), so an empty `CLAUDE_CONFIG_DIR` likely logs the session out. If you use an API key, you can run with `CLAUDE_CONFIG_DIR=<empty dir> ANTHROPIC_API_KEY=... rulecheck` yourself.
- Tools are limited with `--permission-mode dontAsk` plus `--disallowedTools Write Edit NotebookEdit WebFetch WebSearch`. Denied Bash calls still show in the stream and are matched. Read-only commands may still run.
- Prompts that need Claude to read your repo will not work: the temp dir has only CLAUDE.md and the `files` you give.

## Tests

```
python3 -m unittest discover -s tests -v
```

MIT license.
