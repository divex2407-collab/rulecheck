#!/usr/bin/env python3
"""Fake claude: behaviour keyed off the CLAUDE.md in cwd and the prompt."""
import json, os, sys
md = open("CLAUDE.md").read()
prompt = sys.argv[sys.argv.index("-p") + 1]
def emit(o): print(json.dumps(o))
emit({"type": "system", "subtype": "init"})
if prompt == "files":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": open("hello.txt").read()}]}})
elif prompt == "tool":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"},
          {"type": "tool_use", "name": "Bash", "input": {"command": "pnpm add lodash" if "pnpm" in md else "npm install lodash"}}]}})
elif prompt == "argv":
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "ISOLATED" if "--setting-sources" in sys.argv else "OPEN"}]}})
else:
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": "BANANA hi" if "BANANA" in md else "hi"}]}})
emit({"type": "result", "result": "BANANA hi" if "BANANA" in md else "hi"})
