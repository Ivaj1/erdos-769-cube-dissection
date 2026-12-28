set -euo pipefail
g++ -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -O3 -std=c++20 sim4.cpp -o sim4
for j in 3 5 6 7 9 10 11 12 13 14 15 16 17 18 8 4;do
  if [ "$j" = 4 ];then cat rest4-0.bin rest4-1300000.bin rest4-1650000.bin >combined.bin; file=combined.bin
  else file=rest$j.bin;fi
  n=$(($(stat -c%s "$file")/34))
  b=0;: >maybe$j.bin
  while [ "$b" -lt "$n" ];do
    a=$b;b=$((a+30000));if [ "$b" -gt "$n" ]; then b=$n;fi
    dd if="$file" bs=34 skip=$a count=$((b-a)) status=none | nice -n 12 ./sim4 "$j" 5000 90 >>maybe$j.bin 2>deep$j-$a.log
    tail -1 deep$j-$a.log
  done
  echo "Family $j done"
done
