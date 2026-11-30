#!/usr/bin/env bash
# Usage: study/archive/v2/run.sh MODEL RUNS COND...   COND: d0 L0 mid150 mid600 mid1500 top1500 end1500 d30k d100k
# Controls (haiku): mid150s2 d100ks2 mid150off mid150scope
# Writes study/archive/v2/raw/MODEL_COND.json (skips cells that exist). Needs the claude CLI logged in. Always isolated.
set -u
command -v timeout >/dev/null || { if command -v gtimeout >/dev/null; then timeout() { gtimeout "$@"; }; else echo "warning: no timeout or gtimeout found, running without a time limit" >&2; timeout() { shift; "$@"; }; fi; }  # stock macOS has no timeout
here=$(cd "$(dirname "$0")" && pwd)
model=$1 runs=$2; shift 2
mkdir -p "$here/raw"
spec=$(mktemp)
python3 -c "import json,sys; s=json.load(open(sys.argv[1])); s['model'],s['runs']=sys.argv[2],int(sys.argv[3]); json.dump(s,open(sys.argv[4],'w'))" \
  "$here/../v1/spec.json" "$model" "$runs" "$spec"
for c in "$@"; do
  out="$here/raw/${model}_$c.json"
  [ -e "$out" ] && { echo "skip $c (exists)"; continue; }
  md=$c pre=()
  case $c in
    d0) md=L0 ;;
    d30k|d100k) md=L0; pre=(--prefill "$here/prefill/$c.txt") ;;
    d100ks2) md=L0; pre=(--prefill "$here/prefill/d100k_s2.txt") ;;
    L0|mid150s2|mid150off|mid150scope|mid150|mid600|mid1500|top1500|end1500) ;;
    *) echo "bad cond $c" >&2; continue ;;
  esac
  timeout 6000 python3 "$here/../../../rulecheck.py" "$spec" --claude-md "$here/variants/$md.md" "${pre[@]+"${pre[@]}"}" \
    --isolate --jobs 6 --min 0 --json > "$out.tmp" && mv "$out.tmp" "$out" || { echo "failed $c" >&2; rm -f "$out.tmp"; }
done
rm -f "$spec"
