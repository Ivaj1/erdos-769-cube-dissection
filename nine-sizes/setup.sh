set -euo pipefail
cp base/reference/{rank.txt,rule*.txt,axes*.txt,choices.txt,remaining.txt,strong.txt,dual.txt,lifts.txt,ceilings.txt} .
cp base/prior/reference/tri.txt .
cp official/qs9.cpp .
python3 checkaudit.py >git8.log
ln -s base/prior prior
for src in fast sim2 controls_sim;do
    p=$src;if [ "$src" = controls_sim ];then p=bigger;fi
    input=base/$src.cpp
    if [ "$src" = controls_sim ];then input=official/$src.cpp;fi
    nice -n 10 g++ -std=c++20 -O3 $input -o $p
done
python3 base/positive.py >pos.log 2>posd.log
cmp positives.json base/reference/positives.json
cmp pos.log base/reference/pos.log
nice -n 10 g++ -O3 -std=c++20 -DLOWER_BOARDS prior/filter.cpp -o old
./old ttrail.txt <base/reference/terminal.txt >tleft.txt 2>testold.log
test ! -s tleft.txt
python3 base/plusplus.py >plusplus.log
cmp plusplus.log base/reference/plusplus.log
cmp remaining.txt base/reference/remaining.txt
cmp strong.txt base/reference/strong.txt
cat pos.log testold.log;tail -1 plusplus.log
python3 costs.py |tail -n+2 >thresholds.txt
