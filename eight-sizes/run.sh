#!/usr/bin/env bash
# Linux x86-64. Compiler and Python executables on PATH.
set -euo pipefail
export LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
base=$(cd "$(dirname "$0")" && pwd)
ref="$base/reference"
mode=${1:-eight}
case "$mode" in check|scale|eight|all) ;; *) echo 'Choose check, scale, eight or all';exit 2;; esac
(cd "$base" && sha256sum --quiet -c SHA256SUMS)
if [ $# -ge 2 ];then mkdir "$2";cd "$2";else cd "$(mktemp -d)";fi
echo "Replay directory $PWD"
cp "$base"/*.cpp "$base"/*.py "$base"/*.sh .
(cd "$base/../seven-sizes"; sha256sum --quiet -c "$base/published.sha256")
cp -R "$base/../seven-sizes" ./prior
cp "$base"/published.sha256 .
build(){
 g++ -std=c++20 -O3 -fsanitize=signed-integer-overflow -fno-sanitize-recover=all "$@"
}
match(){
 for f in "$@";do cmp "$ref/$f" "$f";done
}
cp prior/reference/tri.txt .
cp "$ref"/{rank,ceilings,dual,lifts,choices}.txt .
build -DLOWER_BOARDS prior/filter.cpp -o old
./old trailcheck.txt <"$ref"/terminal.txt >oldleft.txt
test ! -s oldleft.txt
build -DREFINE alternative.cpp -o independent
./independent tri.txt "$ref/terminal.txt" "$ref/forty/terminal.txt" >secondary.txt
test ! -s secondary.txt
if [ "$mode" = check ];then
 python3 plusplus.py >plusplus.log
match plusplus.log strong.txt remaining.txt choices.txt
python3 limits.py >limits.log
 match envelope.txt limit{9..15}.txt open9.txt open9-by-family.txt limits.log
 python3 inspect_run.py "$ref"
 echo 'Quick arithmetic checks completed. No completeness claim from quick checks.'
 exit 0
fi
build prior/network.cpp -o network
./network >fullnet.txt 2>network.log
cmp fullnet.txt prior/reference/fullnet.txt
python3 prior/anchors.py >tri.txt
cmp tri.txt prior/reference/tri.txt
build residue.cpp -o residue
build rank.cpp -o rank
build ceiling.cpp -o ceiling
build dual.cpp -o dual
build first4.cpp -o first
./residue 10 >unsigned10.txt
./rank <unsigned10.txt >rank.txt
./ceiling <rank.txt >ceilings.txt
./dual <rank.txt >dual.txt
./first >lifts.txt
python3 plusplus.py >plusplus.log
match plusplus.log strong.txt remaining.txt choices.txt
python3 limits.py >limits.log
python3 grids1.py >regression.log
match unsigned10.txt rank.txt ceilings.txt dual.txt lifts.txt limits.log envelope.txt limit{9..15}.txt regression.log open9.txt open9-by-family.txt
if [ "$mode" = scale ];then echo 'Scale replay completed. The size-nine refinement assumes the uniform exclusions.';exit 0;fi
build fast.cpp -o fast
build sim2.cpp -o sim2
build sim4.cpp -o sim4
build verify.cpp -o verify
python3 axes.py >axes.log
python3 pick.py >pick.log
match axes.log rule{3..18}.txt
for j in {3..18};do
 ./fast 47 8 "$j" "$j" 2>"fast$j.log" |gzip -1 >"fast$j.bin.gz"
 tail -1 "fast$j.log"
 if [ "$j" -eq 4 ];then
    for ab in "0 1300000" "1300000 1650000" "1650000 2223523";do
        read -r a b <<< "$ab"
        python3 interval.py fast4.bin.gz "$a" "$b" | ./sim2 4 180 38 >rest4-$a.bin 2>rest4-$a.log
    done
 else
    gzip -dc "fast$j.bin.gz" |./sim2 "$j" 180 38 >"rest$j.bin" 2>"rest$j.log"
 fi
done
bash deep.sh
bash end.sh
match before.txt terminal.txt trail.txt positives.json pos.log
build alternative.cpp -o independent_fast
./independent_fast tri.txt before.txt >recheck-primary.txt
./independent tri.txt recheck-primary.txt >recheck-refined.txt
match recheck-primary.txt recheck-refined.txt
test ! -s recheck-refined.txt
test ! -s oldleft.txt
python3 census.py >census8.txt
match census8.txt
if [ "$mode" = eight ];then echo 'Eight-size replay passed.';exit 0;fi
build aux.cpp -o aux
for spec in 28-9 33-7; do
 k=${spec%-*}
 ./aux "$k" "${spec#*-}" >aux$k.txt 2>aux$k.log
 ./old aux$k-trail.txt <aux$k.txt >aux$k-left.txt 2>aux$k-test.log
 test ! -s aux$k-left.txt
 match aux$k.txt aux$k-trail.txt
done
bash aux.sh
match forty/terminal.txt forty/thirds.txt forty/trail.txt forty/thirds-trail.txt
test ! -s forty/thirds-left.txt && test ! -s forty/left.txt || exit 1
bash nine.sh
python3 more.py
test ! -s nine/left.txt
test ! -s nine/terminal.txt
python3 census.py 5 6 7 10 11 12 13 16 17 >census.txt
match census.txt nine/terminal.txt
echo 'All stated computations replayed. Larger cases remain open.'
