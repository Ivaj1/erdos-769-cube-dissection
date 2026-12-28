#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source ../inputs.sh
mode=${1:-short}
case "$mode" in short|full) ;; *) echo 'Choose short or full' >&2;exit 2;; esac
code="$here/independent-audit"
ref="$here/reference"
previous="$here/../eight-sizes"
tri="$here/../seven-sizes/reference/tri.txt"
cd "$(mktemp -d -p "${TMPDIR:-/tmp}" audit769.XXXXXXXX)"
echo "Scratch directory $PWD"
check() {
    local name=$1
    shift
    "$@" |tee "$name.log"
    cmp "$name.log" "$ref/$name.log"
}
check coverage python3 "$code/coverage.py" "$here"
check constructions python3 "$code/constructions.py" "$here/../seven-sizes/reference/witnesses.json"
check bounds python3 "$code/bounds.py" "$ref" "$previous/reference" "$tri"
check duration python3 "$code/duration.py" "$here"
sed '/^int main(/,$d' "$previous/independent-audit/lifting.cpp" >lifting-core.inc
for name in lift-check pulses low-dp thirds;do
    g++ -std=c++20 -O3 -fsanitize=undefined -fno-sanitize-recover=all \
        -I"$PWD" "$code/$name.cpp" -o "$name"
done
./thirds >thirds.txt 2>thirds.log
cmp thirds.log "$ref/thirds.log"
check thirds-result python3 "$code/thirds.py" thirds.txt "$here"
check lift-check ./lift-check "$ref" "$previous/reference"
check pulses ./pulses "$ref" "$previous/reference"
check low-dp ./low-dp "$tri" "$ref"
if [ "$mode" = full ];then
    g++ -std=c++20 -O3 -fsanitize=signed-integer-overflow,shift \
        -fno-sanitize-recover=all "$code/direct.cpp" -o direct
    for item in 3 43 84 9 46 86 15 18 85 44 45 14;do
        case "$item" in
          4?|8?) j=${item:0:1}; h=${item:1:1};;
          *) j=$item; h=0;;
        esac
        ./direct "$ref" "$previous/reference" "$tri" "$j" "$h" > "$item.out" 2>"$item.log"
        gzip -dc "$here/streams/p$item.gz" | cmp "$item.out" -
        cat "$item.log" |tee -a direct.log
    done
    cmp direct.log "$ref/direct.log"
fi
echo "Independent checks passed ($mode)"
