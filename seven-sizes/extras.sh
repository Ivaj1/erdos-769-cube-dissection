#!/usr/bin/env bash
# Run in a freshly populated build directory with generator, small and tri.txt.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
root="$(cd "$(dirname "$0")" && pwd)"
ref="$root/reference"
extra=()
if [[ "${SANITIZE:-0}" == 1 ]]; then extra=(-fsanitize=signed-integer-overflow -fno-sanitize-recover=all); fi
compile() {
    "${CXX:-g++}" -std=c++17 -O3 "${extra[@]}" "$@"
}
echo "Refining the absolute scale bound"
python3 "$root/laplacian.py" >laplacian.log
compile "$root/independent.cpp" -o independent
./independent >second.log
head -7 laplacian.log | cmp - second.log
cmp laplacian.log "$ref/laplacian.log"
echo "Checking final batches of the exceptional initial set"
compile "$root/basis.cpp" -o basis
./basis >basis.log
cmp basis.log "$ref/basis.log"
python3 "$root/refine.py" >refine.log
cmp refine.log "$ref/refine.log"
echo "Generating the two extra uniform reductions for eight lengths"
compile -DEIGHT_AUX "$root/generator.cpp" -o gen8
./gen8 28 8 >s28-8.txt 2>g28-8.log
./generator 40 7 >s40-7.txt 2>g40-7.log
for spec in 28-8 40-7; do
    cmp "s$spec.txt" "$ref/s$spec.txt"
    ./small "rem$spec.txt" <"s$spec.txt" >"left$spec.txt" 2>"filter$spec.log"
    test ! -s "left$spec.txt"
    cmp "rem$spec.txt" "$ref/rem$spec.txt"
    cmp "filter$spec.log" "$ref/filter$spec.log"
done
echo "Additional graph, eight-length and uniform-branch checks passed"
