#!/usr/bin/env python3
"""Fake claude: behaviour keyed off the CLAUDE.md in cwd and the prompt."""
import json, os, sys
md = open("CLAUDE.md").read()
prompt = sys.argv[sys.argv.index("-p") + 1]
if prompt.startswith("--"):  # no prompt after -p: it comes on stdin
    prompt = None
def emit(o): print(json.dumps(o))
emit({"type": "system", "subtype": "init", "session_id": "sess-123", "model": "fake-model-1"})
if prompt is None:
    sys.stdin.read()
    emit({"type": "assistant", "message": {"model": "fake-model-1", "content": [{"type": "text", "text": "OK"}]}})
    emit({"type": "result", "result": "OK", "session_id": "sess-123"})
    sys.exit(0)
if "--resume" in sys.argv:
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "RESUMED " + sys.argv[sys.argv.index("--resume") + 1]}]}})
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
emit({"type": "result", "result": "BANANA hi" if "BANANA" in md else "hi"})
