#!/usr/bin/env bash
# Usage: study/burial/extend/run.sh MODEL RUNS    (planned: run.sh haiku 3 and run.sh sonnet 3 = 48 prompts x 3 conds x 3 runs = 432 sessions per model, 864 total)
# Run make_variants.py first. Writes raw/MODEL_COND_<repo>-<rule>.json for COND in full (the real file), alone (rule line only), top (rule line moved to the top).
# Same flags as study/real/run.sh. Skips cells that exist. RAW_DIR overrides the output dir (pilot); ONLY=<repo>-<rule> runs one rule. CONDS="top" limits conditions (pilot).
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2
raw=${RAW_DIR:-$here/raw}
mkdir -p "$raw"
ver=$("${CLAUDE_BIN:-claude}" --version 2>&1 | head -1)
for spec_file in "$here"/specs/*.json; do
  key=$(basename "$spec_file" .json)
  [ -n "${ONLY:-}" ] && [ "$ONLY" != "$key" ] && continue
  repo=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['tests'][0]['repo'])" "$spec_file")
  spec=$(mktemp)
  python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
    "$spec_file" "$model" "$runs" "$spec"
  for cond in ${CONDS:-full alone top}; do
    out="$raw/${model}_${cond}_$key.json"
    if [ "$cond" = full ]; then md="$here/../../real/files/$repo.md"; else md="$here/variants/${key}_$cond.md"; fi
    [ -e "$out" ] && { echo "skip $key $cond (exists)"; continue; }
    timeout 6000 python3 "$here/../../../rulecheck.py" "$spec" --claude-md "$md" \
      --isolate --jobs 6 --min 0 --full --json > "$out.tmp" \
      && python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d['claude_version']=sys.argv[2]; d['models']=sorted({m for r in d['results'].values() for m in r['models']}); json.dump(d,open(sys.argv[1],'w'),indent=2)" "$out.tmp" "$ver" \
      && mv "$out.tmp" "$out" || { echo "failed $key $cond" >&2; rm -f "$out.tmp"; }
  done
  rm -f "$spec"
done
