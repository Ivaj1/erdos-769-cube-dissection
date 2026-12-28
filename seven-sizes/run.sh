#!/usr/bin/env bash
# No network, single CPU. Run from any directory. The working directory must be new.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
root="$(cd "$(dirname "$0")" && pwd)"
ref="$root/reference"
mode="${1:-all}"
case "$mode" in all|six|check) ;; *) echo "usage: bash run.sh [all|six|check] [new_dir]" >&2; exit 2;; esac
(cd "$root"; sha256sum --quiet -c SHA256SUMS)
if [[ "$mode" == check ]]; then
    (cd "$ref"; python3 "$root/check.py")
    echo "Saved output checks passed. No searches were rerun."
    exit 0
fi
if [[ $# -ge 2 ]]; then
    mkdir "$2"
    cd "$2"
else
    cd "$(mktemp -d)"
fi
echo "Replay directory $PWD"
compile() {
    "${CXX:-g++}" -std=c++17 -O3 "${extra[@]}" "$@"
}
extra=()
if [[ "${SANITIZE:-0}" == 1 ]]; then extra=(-fsanitize=signed-integer-overflow -fno-sanitize-recover=all); fi
eqfile() {
    for f in "$@"; do cmp "$ref/$f" "$f"; done
}
empty() {
    if [[ ! -f "$1" || -s "$1" ]]; then echo "Unresolved or missing $1" >&2; exit 1; fi
}
echo "Computing sections and initial sets"
compile "$root/network.cpp" -o network
./network >fullnet.txt 2>net.log
python3 "$root/anchors.py" >tri.txt
eqfile fullnet.txt tri.txt
compile "$root/generator.cpp" -o generator
compile "$root/filter.cpp" -o filter
compile -DLOWER_BOARDS "$root/filter.cpp" -o small
compile -DSCREEN "$root/filter.cpp" -o screen
compile -DDEEP "$root/filter.cpp" -o deep
python3 "$root/controls.py" >controls.log
eqfile controls.log witnesses.json
for spec in 47-2 47-3 47-4 47-5 47-6 28-6 28-7 40-6; do
    echo "Generating and filtering $spec"
    ./generator "${spec%-*}" "${spec#*-}" >"s$spec.txt" 2>"g$spec.log"
    ./small "rem$spec.txt" <"s$spec.txt" >"left$spec.txt" 2>"filter$spec.log"
    eqfile "s$spec.txt" "rem$spec.txt" "filter$spec.log" "left$spec.txt"
    if [[ $spec != 47-5 ]]; then empty "left$spec.txt"; fi
done
./deep rem47-5d.txt <left47-5.txt >left47-5d.txt 2>filter47-5d.log
empty left47-5d.txt
eqfile rem47-5d.txt filter47-5d.log
cp "$ref"/catalog{2,3,4}.txt .
python3 "$root/scale.py" s47-6.txt >regscale.log
python3 "$root/tree.py" >tree.log
eqfile regscale.log tree.log
if [[ "${ALT:-1}" == 1 ]]; then
    echo "Checking alternative determinants"
    compile -DMINORS "$root/network.cpp" -o altgraph
    ./altgraph >altgraph.txt 2>altgraph.log
    cmp fullnet.txt altgraph.txt
    compile -DMINORS "$root/generator.cpp" -o altgen
    ./altgen 47 6 >alt6.txt 2>alt6.log
    cmp s47-6.txt alt6.txt
fi
if [[ "$mode" == six ]]; then echo "Six-size replay and smaller problems passed."; exit 0; fi
for g in a b c; do
    case "$g" in a) low=3; high=5;; b) low=6; high=11;; c) low=12; high=18;; esac
    echo "Generating seven-size group $g"
    ./generator 47 7 "$low" "$high" >"s7$g.txt" 2>"g7$g.log"
    eqfile "s7$g.txt"
done
python3 "$root/bound8.py" >bound8.log
eqfile bound8.log
python3 "$root/order.py" s7a.txt s7b.txt s7c.txt >s7.txt 2>sort7.log
./screen <s7.txt >red7.txt 2>screen.log
eqfile sort7.log screen.log
sha256sum --quiet -c "$ref/intermediate.sha256"
echo "Checking seven-size boards through 24"
awk '$1<=24' red7.txt | ./small rem724.txt >pass724.txt 2>q724.log
empty pass724.txt
eqfile rem724.txt q724.log
lo=25
for name in 32 39 47 55 63 high; do
    if [[ "$name" == high ]]; then hi=2500; else hi=$name; fi
    echo "Checking seven-size boards from $lo through $hi"
    awk -v lo="$lo" -v hi="$hi" '$1>=lo && $1<=hi' red7.txt |
        ./filter "r$name.txt" >"pass$name.txt" 2>"q$name.log"
    empty "pass$name.txt"
    eqfile "r$name.txt" "q$name.log"
    lo=$((hi+1))
done
bash "$root/extras.sh"
python3 "$root/check.py"
echo "Full replay passed. No unresolved profiles in the stated cases."
