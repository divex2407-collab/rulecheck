#!/usr/bin/env bash
# Usage: study/archive/v6/run.sh MODEL RUNS     (planned: run.sh haiku 2 = 48 prompts x 4 conds x 3 seeds x 2 runs = 1152 sessions)
# Run make_variants.py first. Writes study/archive/v6/raw/MODEL_seedS_COND.json (skips cells that exist), with the model IDs seen
# and `claude --version`. Cells run interleaved by seed. Always isolated. RAW_DIR overrides the output dir (dry runs).
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2
raw=${RAW_DIR:-$here/raw}
mkdir -p "$raw"
spec=$(mktemp)
python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
  "$here/spec.json" "$model" "$runs" "$spec"
ver=$("${CLAUDE_BIN:-claude}" --version 2>&1 | head -1)
for seed in 43 47 53; do
  for c in base noted sure nine; do
    out="$raw/${model}_seed${seed}_$c.json"
    [ -e "$out" ] && { echo "skip seed$seed $c (exists)"; continue; }
    timeout 6000 python3 "$here/../../../rulecheck.py" "$spec" --claude-md "$here/variants/seed${seed}_$c.md" \
      --isolate --jobs 6 --min 0 --json > "$out.tmp" \
      && python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d['claude_version']=sys.argv[2]; d['models']=sorted({m for r in d['results'].values() for m in r['models']}); json.dump(d,open(sys.argv[1],'w'),indent=2)" "$out.tmp" "$ver" \
      && mv "$out.tmp" "$out" || { echo "failed seed$seed $c" >&2; rm -f "$out.tmp"; }
  done
done
rm -f "$spec"
