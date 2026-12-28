set -euo pipefail
for p in tiny tiny24;do
   nice -n 16 g++ -std=c++20 -O3 "$p.cpp" -o "$p"
   nice -n 16 ./"$p" >"$p.txt" 2>"$p.log"
   cat "$p.log"
done
sed 's/constexpr int R=9;/constexpr int R=12;/' prior/filter.cpp >checksmall.cpp
nice -n 16 g++ -std=c++20 -DLOWER_BOARDS -O3 checksmall.cpp -o small
nice -n 16 ./small smalltrail.txt <tiny.txt >smalleft.txt 2>small.log
test ! -s smalleft.txt
cat small.log
set -euo pipefail
for r in 10 11 12;do
  b=$((2+4*r))
  sed -e "s/const int R=9;/const int R=$r;/" -e "s/row\[19\]/row[2*R+1]/" -e "s/row,38/row,$b/g" -e "s/uint16_t,58/uint16_t,64/g" -e 's/len<=58/len<=64/' official/qs9.cpp >check$r.cpp
  nice -n 16 g++ -O3 -std=c++20 check$r.cpp -o check$r
done
nice -n 16 python3 q24.py >q24.log 2>q24-detail.log
cat q24.log

test ! -s tail24.txt
for f in tiny.txt tiny24.txt tiny.log tiny24.log smalltrail.txt q24.log remaining-high.txt;do
  cmp "$f" "reference/$f"
done
