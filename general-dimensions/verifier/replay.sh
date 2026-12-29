#!/usr/bin/env bash
# Run from any working directory. The program writes only in a temporary directory.
set -eu
export LC_ALL=C
here=$(cd -- "$(dirname -- "$0")" && pwd)
base=$(dirname -- "$here")
build=$(mktemp -d)
trap 'rm -rf -- "$build"' EXIT
cd "$build"
for program in orders pairs; do
    "${CXX:-g++}" -std=c++20 -O3 -Wall -Wextra -pedantic -fsanitize=undefined \
        -fno-sanitize-recover=all "$here/$program.cpp" -o "$program"
done
./orders >fresh.txt 2>stats.txt
./pairs <fresh.txt >hits.txt 2>matched.txt
python3 -B "$here/identities.py" "$base" . >checks.txt
python3 -B "$here/estimates.py" >estimates.txt
for f in stats.txt matched.txt checks.txt estimates.txt; do
    cmp "$f" "$here/evidence/$f"
    cat "$f"
done
