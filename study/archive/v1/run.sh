#!/usr/bin/env bash
# Usage: study/archive/v1/run.sh MODEL RUNS COND...   e.g. study/archive/v1/run.sh haiku 10 none plain caps reason buried
# Writes study/archive/v1/raw/MODEL_COND.json. Needs the claude CLI logged in. Always isolated.
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2; shift 2
spec=$(mktemp)
python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
  "$here/spec.json" "$model" "$runs" "$spec"
for c in "$@"; do
  timeout 3000 python3 "$here/../../../rulecheck.py" "$spec" --claude-md "$here/variants/$c.md" \
    --isolate --jobs 6 --min 0 --json > "$here/raw/${model}_$c.json"
done
rm -f "$spec"
