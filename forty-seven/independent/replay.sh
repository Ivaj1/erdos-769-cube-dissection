#!/usr/bin/env bash
# Ivaj, with OpenAI Codex. The witness file supplies positive controls.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
here=$(cd -- "$(dirname -- "$0")" && pwd)
source_dir=$(dirname "$here")
reference="$source_dir/reference"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cxx=${CXX:-g++}
flags=(-O3 -std=c++17 -Wall -Wextra -fsanitize=signed-integer-overflow -fno-sanitize-recover=all)
for src in cliques queues adjacent; do
    "$cxx" "${flags[@]}" "$here/$src.cpp" -o "$src"
done
./cliques 2>&1
python3 "$here/direct.py" "$reference/witnesses.json"
python3 "$here/compare.py" "$reference"
./adjacent > triples.txt
# Print each triple from the archive code without changing its recurrence.
sed '/for(const auto\& z:built\[k\]){/a\            cerr<<int(pin)<<" "<<k<<" "<<z[0]<<" "<<z[1]<<" "<<z[2]<<"\\n";' "$source_dir/blocks.cpp" > listed.cpp
"$cxx" "${flags[@]}" listed.cpp -o listed
./listed > blocks.log 2> reference-triples.txt
cmp blocks.log "$reference/blocks.log"
cmp triples.txt reference-triples.txt
sha256sum triples.txt
python3 "$here/graphs.py" "$reference/witnesses.json"
./queues all.txt small-direct.txt positive.txt > retained.txt 2> queue.log
cat queue.log
cmp retained.txt positive.txt
echo 'The retained list matches exactly the 17 nontrivial positive controls.'
