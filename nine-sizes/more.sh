set -euo pipefail
for p in pairs nineL short8 full30;do
   nice -n 16 g++ -O3 -std=c++20 "$p.cpp" -o "$p"
done
awk '{printf "%s %s",$1,$2;for(i=5;i<=NF;i++)printf " %s",$i;print ""}' ord.txt >surviving.txt
awk '$1==9 && $2==3' rank.txt >s9.txt
python3 - <<'PY' >all6.txt
for i in range(7):print(6,3,*([1]*i+[2]*(6-i)))
PY
nice -n 16 ./pairs 6 8 5000000 3 5 1 <surviving.txt >pairs.txt 2>pairs.log
nice -n 16 ./pairs 9 9 5000000 3 3 1 <s9.txt >pairs9.txt 2>pairs9.log
nice -n 16 ./pairs 6 6 5000000 3 5 1 <all6.txt >pairs6.txt 2>pairs6.log
for p in pairs pairs9 pairs6;do
   awk 'NF==9 && $5!=0 {exit 1}' "$p.log"
   awk 'NF==9 {print $1,$2,$3,$4,$5,$6,$7,$8}' "$p.log" > "$p.counts"
   cmp "$p.counts" "counts/$p.log"
done
nice -n 16 python3 rays.py >rays.log
nice -n 16 python3 rays6.py >rays6.log
nice -n 16 python3 rays9.py >rays9.log
nice -n 16 ./short8 >short8.txt 2>short8.log
nice -n 16 ./full30 <short8.txt >best8.txt 2>best8.log
nice -n 16 ./nineL >nineL.txt 2>nineL.log
nice -n 16 ./rarer <nineL.txt >p9L.txt 2>p9L.log
nice -n 16 python3 integrated.py >integrated.log
for p in surviving s9 all6 pairs pairs9 pairs6 short8 best8 nineL p9L integrated;do
    cmp $p.txt reference/$p.txt
done
for p in rays rays6 rays9 best8 p9L integrated;do
    cmp $p.log reference/$p.log
done
cat best8.log p9L.log
tail -15 integrated.log
nice -n 16 python3 auditshape.py >shapecheck.log
cmp shapecheck.log reference/shapecheck.log
cat shapecheck.log
