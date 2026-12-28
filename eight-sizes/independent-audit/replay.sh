#!/usr/bin/env bash
# Pass the working directory from "bash run.sh all" to include all streams.
set -euo pipefail
export LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/.." && pwd)
ref="$root/reference"
prev="$root/../seven-sizes"
(cd "$root"; sha256sum --quiet -c SHA256SUMS)
(cd "$prev"; sha256sum --quiet -c "$root/published.sha256")
work=$(mktemp -d)
echo "Separate checks in $work"
build(){
    g++ -std=c++20 -O3 -fsanitize=undefined -fno-sanitize-recover=all "$here/$1.cpp" -o "$work/$1"
}
check(){
    local name=$1
    shift
    "$@" | tee "$work/$name.log"
    cmp "$here/$name.log" "$work/$name.log"
}
for source in sim4 qs9 controls_sim; do
    g++ -std=c++20 -O2 -I"$root" -DSCHEDULE="\"$source.cpp\"" "$here/key.cpp" -o "$work/key"
    "$work/key"
done
check graphs python3 "$here/graphs.py" "$ref"
build signs
check signs "$work/signs" "$ref"
build projections
check projections "$work/projections" "$ref"
build lifting
check lifting "$work/lifting" "$ref/rank.txt" "$ref/choices.txt"
check grids python3 "$here/grids.py" "$ref" "$prev/reference/tri.txt"
build templates
check templates "$work/templates" "$ref" "$prev/reference"
if [ "$#" = 1 ]; then
    check streams python3 "$here/streams.py" "$ref" "$1"
else
    echo "Stream checks skipped. Supply the complete run.sh all replay directory to include them."
fi
