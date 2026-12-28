#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
unset PYTHONOPTIMIZE
cd "$(dirname "$0")"
code="$PWD"
base="$(cd .. && pwd)"
expected="$code/evidence"
mode="${1:-audit}"
case "$mode" in audit|audit-all) ;; *) exit 2;; esac
cd "$(mktemp -d "${TMPDIR:-/tmp}/check769.XXXXXXXX")"
echo "Scratch directory $PWD"
python3 "$code/extract.py" "$base/reference" data
check() {
    local file="$1"
    shift
    "$@" | tee "$file"
    cmp "$file" "$expected/$file"
}
compile() {
    g++ -O3 -std=c++20 -fsanitize=signed-integer-overflow,shift -fno-sanitize-recover=all "$@"
}
check stock.log python3 "$code/stock.py" "$base" data
check split.log python3 "$code/split.py" "$base" data
check agenda.log python3 "$code/agenda.py" "$base" data .
compile "$code/strips.cpp" -o plain
compile "$code/counts.cpp" -I"$base/../nine-sizes/independent-audit" -o counts
compile -DMINORS "$base/rectangle.cpp" -o minors
./minors >rectangles.txt 2>minors.log
cmp rectangles.txt data/rectangle.txt
cmp minors.log "$expected/minors.log"
./counts <data/correction.txt >counts.raw 2>counts.log
cmp counts.log "$expected/counts.log"
LC_ALL=C sort -u counts.raw >counts.unique
test "$(wc -l <counts.unique)" -eq 3304
./plain "$base" 600000 300 <data/deep-b.txt >plain.out 2>plain.log
test ! -s plain.out
cmp plain.log "$expected/plain.log"
{ cat "$code/positive.txt";echo "40 22 17 10 2 9 1 8 6 7 4 6 10 5 7 4 6 3 2 1 2"; } | ./plain "$base" 20000 200 >controls.out
cmp "$code/positive.txt" controls.out
g++ -O3 -std=c++20 -DREUSE "$code/strips.cpp" -o strips
python3 "$code/examples.py" "$base" examples.txt
cmp examples.txt "$expected/examples.txt"
./strips "$base" 20000 200 <examples.txt >examples.out 2>examples.log
cmp examples.out examples.txt
grep -F 'inner limits 0 schedule limits 0' examples.log
./strips "$base" 20000 250 <counts.unique >counts.pending 2>counts.tests
test ! -s counts.pending
cmp counts.tests "$expected/counts.tests"
cat counts.log counts.tests plain.log
if [ "$mode" = audit-all ];then
    compile "$code/flows.cpp" -o flows
    ./flows "$base" data 1 >single.out 2>single.log
    cmp single.log "$expected/single.log"
    ./flows "$base" data 0 >rect.out 2>rect.log
    cmp rect.log "$expected/rect.log"
    ./strips "$base" 25000 250 <positioned.txt >batch.out 2>batch.log
    cmp batch.log "$expected/batch.log"
    cmp batch.out "$expected/batch.out"
    ./strips "$base" 800000 900 <batch.out >retry.out 2>retry.log
    cmp retry.log "$expected/retry.log"
    test ! -s retry.out
    tail -1 batch.log
    cat retry.log
fi
echo "Checks passed ($mode)"
