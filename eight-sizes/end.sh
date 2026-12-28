set -euo pipefail
python3 finish.py > finish.log
cp terminal.txt before.txt
python3 three.py >three.log 2>last.log
cat three.log
g++ -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -std=c++20 -O3 -DLOWER_BOARDS prior/filter.cpp -o old
./old trail.txt <terminal.txt >oldleft.txt 2>old.log
tail -5 old.log
wc -l terminal.txt oldleft.txt
g++ -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -std=c++20 -O3 controls_sim.cpp -o bigger
python3 positive.py >pos.log 2>pos-debug.log
cat pos.log
