#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# The run.sh full entry point copies this driver to a fresh directory.
unset PYTHONOPTIMIZE
cd "$(dirname "$0")"
python3 inputs.py
for f in rectangle single layer nomemo keytest cap fast quint general;do
    g++ -std=c++17 -O3 "$f.cpp" -o "$f"
done
./rectangle >rectangle.txt 2>rect.log
python3 weight3.py >weight3.log
./single <boards.txt >single.txt 2>single.log
python3 weight12.py >weight12.log
python3 supports.py >support.log
python3 plans.py >plans.txt
python3 controls.py
./keytest
./cap 150000 16 120 40 47 cap-pend.txt <before-supports.txt >cap.txt 2>cap.log
awk '$3<=44||$3==54||$3==81||$3==84||$3==90||$3==108' cap-pend.txt |cut -d' ' -f2- >priority.txt
./cap 3000000 16 120 40 47 second-pend.txt <priority.txt >second.txt 2>second.log
cat cap.txt second.txt |awk '$2==40'|sort -u >forty.txt
cat cap.txt second.txt |awk '$2==80||$2==48||$2==56||$2==96'|sort -u >large.txt
cat cap.txt second.txt |awk '$2!=40&&$2!=80&&$2!=48&&$2!=56&&$2!=96'|sort -u >heap.txt
for b in heap forty large;do bash schedule.sh "$b"; done
python3 refine.py 90 56 48 60 >ref.txt 2>ref.log
./cap 500000 16 120 40 47 ref-pend.txt <ref.txt >ref-stock.txt 2>ref-stock.log
cut -d' ' -f2- ref-pend.txt >repeat.txt
./cap 5000000 16 120 40 47 repeat-pend.txt <repeat.txt >repeat-stock.txt 2>repeat-stock.log
cat ref-stock.txt repeat-stock.txt |sort -u |comm -23 - <(cat cap.txt second.txt|sort -u) >add.txt
bash schedule.sh add
cut -d' ' -f2- repeat-pend.txt >sixty.txt
./cap 35000000 60 60 47 47 sixty-pend.txt <sixty.txt >sixty-stock.txt 2>sixty-stock.log
sort -u sixty-stock.txt |comm -23 - <(cat add.txt cap.txt second.txt|sort -u) >tail60.txt
bash schedule.sh tail60
python3 refine.py 72 >rr72.txt 2>rr72.log
./cap 250000 72 72 47 47 rr72-pend.txt <rr72.txt >rr72-stock.txt 2>rr72-stock.log
cut -d' ' -f2- rr72-pend.txt >late72.txt
./cap 5000000 72 72 47 47 late72-pend.txt <late72.txt >late72-stock.txt 2>late72-stock.log
cat rr72-stock.txt late72-stock.txt |sort -u >more72.txt
bash schedule.sh more72
for q in 120 80 96;do
    python3 high.py "$q" >hh$q.txt 2>hh$q.log
    case "$q" in
        120) n=45000 ;; 80) n=25000 ;; 96) n=12000 ;;
    esac
    ./fast "$n" "$q" "$q" 47 47 hi$q-pend.txt <hh$q.txt >hi$q-stock.txt 2>hi$q-stock.log
    cp hi$q-stock.txt new$q.txt
    python3 groups.py <new$q.txt|sort -u >new$q-group.txt
    ./layer 300 45 <new$q-group.txt >new$q-a.txt 2>new$q-a.log
done
./layer 20000 200 <new96-a.txt >new96-b.txt 2>new96-b.log
./layer 350000 900 <new96-b.txt >new96-c.txt 2>new96-c.log
python3 pinned.py
python3 join.py
./fast 135000 80 80 47 47 last80-pend.txt <joined80.txt 2>last80-stock.log |gzip -1n >last80-stock.gz
gzip -dc last80-stock.gz|./layer 200 30 >last80-a.txt 2>last80-a.log
cut -d' ' -f2- last80-pend.txt >end80.txt
./quint 1250000 80 80 47 47 end80-pend.txt <end80.txt 2>end80-stock.log|gzip -1n >end80-stock.gz
gzip -dc end80-stock.gz|./layer 200 30 >end80-a.txt 2>end80-a.log
bash endrun.sh
python3 addcheck.py
./general 12000000 16 120 40 47 correction-pend.txt <correction.txt >correction-stock.txt 2>correction-stock.log
bash slow.sh
./nomemo 600000 900 <deep-b.txt >unmemo.txt 2>unmemo.log
test ! -s unmemo.txt
python3 ledger.py
sha256sum -c Replay.sha256
