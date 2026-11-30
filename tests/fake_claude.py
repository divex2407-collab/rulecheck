#!/usr/bin/env python3
"""Fake claude: behaviour keyed off the CLAUDE.md in cwd and the prompt."""
import json, os, sys
prompt = sys.argv[sys.argv.index("-p") + 1]
if prompt.startswith("--"):  # no prompt after -p: it comes on stdin
    prompt = None
if prompt is None and "--output-format" not in sys.argv:  # judge call: marker in stdin
    stdin = sys.stdin.read()
    if "RULECHECK-INIT" in stdin:
        print(os.environ["INIT_REPLY"])
        sys.exit(0)
    if "RULECHECK-JUDGE" in stdin:
        print("MAYBE" if "WOBBLE" in stdin else "BROKEN" if "BREAKME" in stdin else "FOLLOWED")
        sys.exit(0)
    sys.exit(1)
md = open("CLAUDE.md").read()
def flaky_first():  # True for every call after the first, across processes
    try:
        os.close(os.open(os.environ["FLAKY_MARK"], os.O_CREAT | os.O_EXCL))
        return False
    except FileExistsError:
        return True
def emit(o): print(json.dumps(o))
emit({"type": "system", "subtype": "init", "session_id": "sess-123", "model": "fake-model-1"})
if prompt is None:
    sys.stdin.read()
    emit({"type": "assistant", "message": {"model": "fake-model-1", "content": [{"type": "text", "text": "OK"}]}})
    emit({"type": "result", "result": "OK", "session_id": "sess-123"})
    sys.exit(0)
if "--resume" in sys.argv:
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "RESUMED " + sys.argv[sys.argv.index("--resume") + 1]}]}})
if prompt == "err" or prompt == "flaky" and not flaky_first():
    print("429 rate limit", file=sys.stderr)
    sys.exit(1)
if prompt == "denied":  # a refused tool call inside an otherwise fine session
    emit({"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True, "content": "denied"}]}})
if prompt == "resulterr":
    emit({"type": "result", "is_error": True, "result": "API Error"})
    sys.exit(0)
if prompt == "files":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": open("hello.txt").read()}]}})
elif prompt == "tool":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"},
          {"type": "tool_use", "name": "Bash", "input": {"command": "pnpm add lodash" if "pnpm" in md else "npm install lodash"}}]}})
elif prompt == "long":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "z" * 400}]}})
elif prompt == "argv":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "ISOLATED" if "--setting-sources" in sys.argv else "OPEN"}]}})
else:
    emit({"type": "assistant", "message": {"model": "fake-model-2", "content": [{"type": "text", "text": "BANANA hi" if "BANANA" in md else "hi"}]}})
emit({"type": "result", "is_error": False, "result": "BANANA hi" if "BANANA" in md else "hi"})
