#!/usr/bin/env bash
# From an extracted archive, run 'bash run.sh' or 'bash run.sh audit'.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
root=$(cd -- "$(dirname -- "$0")" && pwd)
ref="$root/reference"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
echo "Using a temporary replay directory"
cd "$work"
cxx=${CXX:-g++}
flags=(-O3 -std=c++17 -fsanitize=signed-integer-overflow -fno-sanitize-recover=all)
build() { local src=$1 dest=$2; shift 2; "$cxx" "${flags[@]}" "$@" "$root/$src.cpp" -o "$dest"; }
match_reference() { for f in "$@"; do cmp -- "$f" "$ref/$f"; done; }
python3 "$root/bound.py" >bound.log
python3 "$root/regression.py" >regression.log
python3 "$root/defect.py" >defect.log
match_reference bound.log regression.log defect.log
build blocks blocks
./blocks >blocks.log
match_reference blocks.log
echo 'Scale, parity and cuboid grammar passed'
build generate generate
./generate catalog >profiles.txt 2>generate.log
match_reference catalog{2,3,4,5}.txt profiles.txt
python3 "$root/six.py" >six.log
match_reference six.log
echo 'Size sets, inventories and the six-length bound reproduced'
build eliminate eliminate
./eliminate residual.txt <profiles.txt >left.txt 2>eliminate.log
test ! -s left.txt
match_reference residual.txt eliminate.log
python3 "$root/controls.py" >controls.log
match_reference controls.log witnesses.json
build calendar calendar
./calendar <residual.txt >calendar-left.txt 2>calendar.log
test ! -s calendar-left.txt
match_reference calendar.log
echo 'All main candidates eliminated. Geometric controls passed.'
python3 "$root/small.py" 15 >small.txt 2>small.log
match_reference small.txt small.log
build eliminate smaller -DSMALL
./smaller remainSmall.txt <small.txt >small-left.txt 2>statsSmall.log
test ! -s small-left.txt
match_reference remainSmall.txt statsSmall.log
python3 "$root/controls.py" ./smaller >positiveSmall.log
cmp controls.log positiveSmall.log
echo 'Small primitive boards passed'
if [[ "${1:-}" = audit ]]; then
    build generate minors -DMINORS
    ./minors alt >alternative.txt 2>alternative.log
    cmp alternative.txt profiles.txt
    for n in 2 3 4 5; do cmp "alt$n.txt" "catalog$n.txt"; done
    build inventory direct
    ./direct >loose.txt 2>loose.log
    match_reference loose.txt
    python3 "$root/slices.py" loose.txt >loose-check.log
    match_reference loose-check.log
    echo 'Alternate linear solver and looser four-size check passed'
fi
echo 'Replay successful'
