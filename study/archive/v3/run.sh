#!/usr/bin/env bash
# Usage: study/archive/v3/run.sh MODEL RUNS COND...   COND: L0 L0scope mid150 mid150scope mid150rel d100k d100kscope realrepo realreposcope
# Writes study/archive/v3/raw/MODEL_COND.json (skips cells that exist), with the model IDs seen and `claude --version`.
# Needs the claude CLI logged in. Always isolated. Run `python3 study/archive/v3/make_variants.py` first if variants/ is missing.
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2; shift 2
mkdir -p "$here/raw"
spec=$(mktemp)
python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
  "$here/spec.json" "$model" "$runs" "$spec"
ver=$("${CLAUDE_BIN:-claude}" --version 2>&1 | head -1)
for c in "$@"; do
  out="$here/raw/${model}_$c.json"
  [ -e "$out" ] && { echo "skip $c (exists)"; continue; }
  md=$c opt=()
  case $c in
    L0|L0scope|mid150|mid150scope|mid150rel) ;;
    d100k) md=L0; opt=(--prefill "$here/../v2/prefill/d100k.txt") ;;
    d100kscope) md=L0scope; opt=(--prefill "$here/../v2/prefill/d100k.txt") ;;
    realrepo|realreposcope) opt=(--fixture "$here/fixture") ;;
    *) echo "bad cond $c" >&2; continue ;;
  esac
  timeout 6000 python3 "$here/../../../rulecheck.py" "$spec" --claude-md "$here/variants/$md.md" "${opt[@]+"${opt[@]}"}" \
    --isolate --jobs 6 --min 0 --json > "$out.tmp" \
    && python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d['claude_version']=sys.argv[2]; d['models']=sorted({m for r in d['results'].values() for m in r['models']}); json.dump(d,open(sys.argv[1],'w'),indent=2)" "$out.tmp" "$ver" \
    && mv "$out.tmp" "$out" || { echo "failed $c" >&2; rm -f "$out.tmp"; }
done
rm -f "$spec"
