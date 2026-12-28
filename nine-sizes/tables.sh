set -euo pipefail
for p in exact order chain thirty distinct rare rarer moment collision;do
    nice -n 14 g++ -O3 -std=c++20 "$p.cpp" -o "$p"
done
nice -n 14 ./exact <choices.txt >exact.txt 2>exact.log
grep -v '^0 8 2 320000 9 7 5 5 3 3 3 3$' exact.txt >sweep.txt
test "$(wc -l <exact.txt)" = 51
test "$(wc -l <sweep.txt)" = 50
nice -n 14 ./order 6 8 500000 3 <rank.txt >ord.txt 2>ord.log
nice -n 14 ./chain 9 9 3000000 4 3 <rank.txt >ch3.txt 2>ch3.log
nice -n 14 ./thirty 9 9 1000000 6 4 <rank.txt >thirty.txt 2>thirty.log
nice -n 14 ./rare >rare.txt 2>rare.log
nice -n 14 ./rarer <rare.txt >rv2.txt 2>rv2.log
nice -n 14 ./distinct 6 7 1000000 3 6 4 <rank.txt >d67-4.txt 2>d67-4.log
nice -n 14 ./distinct 8 8 3000000 3 6 5 <rank.txt >d8-5.txt 2>d8-5.log
nice -n 14 ./distinct 9 9 3000000 3 3 4 <rank.txt >d93.txt 2>d93.log
for v in ch3 rv2 d67-4 d8-5 d93;do test ! -s $v.txt;done
for p in grid finalscale globalproof;do
    nice -n 14 python3 fixed-$p.py >fixed-$p.log
done
cp fixed-global.txt global.txt
cp fixed-final-scales.txt final-scales.txt
cp fixed-upper.txt upper.txt
for p in exact sweep ord ch3 thirty rare rv2 d67-4 d8-5 d93 global final-scales upper thresholds remaining strong;do
   cmp $p.txt reference/$p.txt
done
./collision >collision.log
sed 's/uint16_t,58/uint16_t,96/g;s/len<=58/len<=96/g' official/qs9.cpp >control9.cpp
nice -n 14 g++ -std=c++20 -O3 control9.cpp -o control9
nice -n 14 python3 newtests.py >newtests.log 2>newtests-details.log
cmp newtests.log reference/newtests.log
cmp extra.json reference/extra.json
cat exact.log ord.log ch3.log thirty.log rv2.log collision.log newtests.log
tail -14 fixed-globalproof.log
