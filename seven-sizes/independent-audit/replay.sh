#!/usr/bin/env bash
# Exact checks and a second implementation of the profile exclusions.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
here="$(cd "$(dirname "$0")" && pwd)"
ref="$here/../reference"
older="$here/../../forty-seven/reference"
mode="${1:-all}"
case "$mode" in all|refine|tables) ;; *) echo "Usage: bash replay.sh [all|refine|tables]" >&2; exit 2;; esac
(cd "$here/.."; sha256sum --quiet -c SHA256SUMS)
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
cd "$work"
python3 "$here/verify.py" "$ref" "$older"
python3 "$here/last.py" "$ref"
sort -u "$ref"/s7{a,b,c}.txt | python3 "$here/split.py" "$ref"
if [[ "$mode" == tables ]]; then exit 0; fi
compile() {
    "${CXX:-g++}" -O3 -std=c++17 -fsanitize=signed-integer-overflow -fno-sanitize-recover=all "$here/layers.cpp" "$@"
}
if [[ "$mode" == all ]]; then
    compile -o layers
    ./layers "$ref/tri.txt" positive >keep
    cmp keep positive
    ./layers "$ref/tri.txt" "$ref"/s47-{2,3,4,5}.txt >early.out
    ./layers "$ref/tri.txt" "$ref"/s{47-6,28-6,28-7,28-8,40-6,40-7}.txt >aux.out
    ./layers "$ref/tri.txt" low >low.out
    ./layers "$ref/tri.txt" high >high.out
    compile -DREDUCED -o reduced_check
    ./reduced_check "$ref/tri.txt" reduced >red.out
    cat early.out aux.out high.out low.out red.out >round2
    cmp round2 "$here/round2.txt"
    echo "First pass agrees with the saved list."
fi
compile -DREFINE -o refine
./refine "$ref/tri.txt" positive >keep
cmp keep positive
./refine "$ref/tri.txt" "$here/round2.txt" >remaining
if [[ -s remaining ]]; then cat remaining >&2; exit 1; fi
echo "Second pass complete. No unresolved profile."
