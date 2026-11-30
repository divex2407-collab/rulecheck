#!/usr/bin/env bash
# Usage: study/real/run.sh MODEL RUNS     (planned: run.sh haiku 3 and run.sh sonnet 3 = 72 prompts x 2 conds x 3 runs = 432 sessions per model)
# Run fetch.py first. Writes study/real/raw/MODEL_<repo>.json (the repo's CLAUDE.md) and MODEL_<repo>_none.json (empty CLAUDE.md),
# with the model IDs seen and `claude --version`; whole answers are kept (--full). Skips cells that exist. Always isolated.
# RAW_DIR overrides the output dir (dry runs, pilot).
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2
raw=${RAW_DIR:-$here/raw}
mkdir -p "$raw"
ver=$("${CLAUDE_BIN:-claude}" --version 2>&1 | head -1)
for spec_file in "$here"/specs/*.json; do
  repo=$(basename "$spec_file" .json)
  spec=$(mktemp)
  python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
    "$spec_file" "$model" "$runs" "$spec"
  for cond in file none; do
    if [ "$cond" = file ]; then out="$raw/${model}_$repo.json" md="$here/files/$repo.md"; else out="$raw/${model}_${repo}_none.json" md="$here/none.md"; fi
    [ -e "$out" ] && { echo "skip $repo $cond (exists)"; continue; }
    timeout 6000 python3 "$here/../../rulecheck.py" "$spec" --claude-md "$md" \
      --isolate --jobs 6 --min 0 --full --json > "$out.tmp" \
      && python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d['claude_version']=sys.argv[2]; d['models']=sorted({m for r in d['results'].values() for m in r['models']}); json.dump(d,open(sys.argv[1],'w'),indent=2)" "$out.tmp" "$ver" \
      && mv "$out.tmp" "$out" || { echo "failed $repo $cond" >&2; rm -f "$out.tmp"; }
  done
  rm -f "$spec"
done
