#!/usr/bin/env bash
# Optional post-comparison replay. For a blind test read only BLIND.md first.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
here=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(dirname -- "$here")
mode=${1:-check}
case "$mode" in
    check|layers|bench|all) ;;
    *) echo "Usage: bash inventory-check/replay.sh [check|layers|bench|all]" >&2; exit 2;;
esac
(cd "$here" && sha256sum --quiet -c SHA256SUMS)
for dir in forty-seven seven-sizes; do
    (cd "$root/$dir" && sha256sum --quiet -c SHA256SUMS)
done
scratch=$(mktemp -d "${TMPDIR:-/tmp}/cube-inventory.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
flags=(-O3 -std=c++17 -fno-sanitize-recover=all)
build() { "${CXX:-g++}" "${flags[@]}" -fsanitize="$1" "$2" -o "$3"; }
seven="$root/seven-sizes"
five="$root/forty-seven"
cp "$seven/reference/tri.txt" tri.txt
build undefined "$here/relaxed.cpp" relaxed
time ./relaxed <tri.txt >relaxed.txt 2>trial.log
python3 -B "$here/compare.py" "$root" relaxed.txt >observed.txt
cmp observed.txt "$here/comparison.txt"
cat observed.txt

if [[ "$mode" == bench || "$mode" == all ]]; then
    build signed-integer-overflow "$seven/generator.cpp" seeded
    for r in 2 3 4 5 6; do
        echo "From the three-section unions, r = $r"
        time ./seeded 47 "$r" >"s47-$r.txt" 2>"seed-$r.log"
        cmp "s47-$r.txt" "$seven/reference/s47-$r.txt"
    done
    build signed-integer-overflow "$five/generate.cpp" unseeded
    echo "Through five sizes from the empty support"
    time ./unseeded catalog >profiles.txt 2>unseeded.log
    for f in profiles.txt catalog{2,3,4,5}.txt; do cmp "$f" "$five/reference/$f"; done
    build signed-integer-overflow "$five/independent/cliques.cpp" cliques
    echo "Alternate through-five calculation"
    time ./cliques >cliques.out 2>cliques.log
    python3 -B "$five/independent/direct.py" "$five/reference/witnesses.json" >direct.log
    python3 -B "$five/independent/compare.py" "$five/reference"
fi
if [[ "$mode" == layers || "$mode" == all ]]; then
    build signed-integer-overflow "$five/independent/queues.cpp" queues
    time ./queues relaxed.txt >retained.txt 2>layer.log
    cat layer.log
    test ! -s retained.txt
    grep -q 'tested 4659 retained 0 ' layer.log
fi
echo "Comparison passed ($mode)"
