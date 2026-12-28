set -euo pipefail
mkdir -p nine
g++ -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -std=c++20 -O3 new9.cpp -o new9
g++ -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -std=c++20 -O3 qs9.cpp -o qs9
for j in 7 5 11 17 10 6 12 13 16; do
  nice -n 12 ./new9 47 9 $j $j 2>nine/fast$j.log |gzip -1 >nine/fast$j.bin.gz
  tail -1 nine/fast$j.log
  gzip -dc nine/fast$j.bin.gz |nice -n 12 ./qs9 $j 300 45 >nine/rest$j.bin 2>nine/rest$j.log
  tail -1 nine/rest$j.log
  nice -n 12 ./qs9 $j 20000 150 <nine/rest$j.bin >nine/maybe$j.bin 2>nine/deep$j.log
  tail -1 nine/deep$j.log
done
