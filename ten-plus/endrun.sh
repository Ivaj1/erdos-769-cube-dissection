set -euo pipefail
export LC_ALL=C
for i in 19 3 9;do
 b=g96-$i
 awk -v j="$i" '$4==j' hi96-pend.txt |cut -d' ' -f2- >$b.txt
 nice -n 16 ./quint 1000000 96 96 47 47 $b-pend.txt <$b.txt 2>$b-stock.log|gzip -1n >$b-stock.gz
 cat $b-stock.log
 gzip -dc $b-stock.gz|nice -n 16 python3 groups.py|LC_ALL=C sort -u -S 80M >$b-group.txt
 nice -n16 ./layer 300 45 <$b-group.txt >$b-a.txt 2>$b-a.log
 tail -1 $b-a.log
done
