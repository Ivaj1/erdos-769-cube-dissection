set -euo pipefail
cut -d' ' -f2- reference/pure-late.txt |LC_ALL=C sort -u >late-unique.txt
cmp late-unique.txt reference/late-unique.txt
cmp late-unique.txt <(cut -d' ' -f2- reference/late.txt |LC_ALL=C sort -u)
test "$(wc -l <late-unique.txt)" = 9
nice -n 16 ./old old-tail.txt <late-unique.txt >old-left.txt 2>old-late.log
sed 's/constexpr int MAX = 8;/constexpr int MAX = 9;/' base/alternative.cpp >other9.cpp
nice -n 16 g++ -std=c++20 -O3 -DREFINE other9.cpp -o other9
nice -n 16 ./other9 tri.txt late-unique.txt >other-left.txt 2>other-late.log
cat old-late.log other-late.log
wc -l old-left.txt other-left.txt
nice -n 16 g++ -O3 -std=c++20 -DLOWER_BOARDS -DDEEP prior/filter.cpp -o deep
nice -n 16 ./deep deep-tail.txt <old-left.txt >deep-left.txt 2>deep-late.log
test ! -s other-left.txt
test ! -s deep-left.txt
cat deep-late.log
for k in old deep other; do
   cmp "$k-left.txt" "reference/$k-left.txt"
   cmp "$k-late.log" "counts/$k-late.log"
done
