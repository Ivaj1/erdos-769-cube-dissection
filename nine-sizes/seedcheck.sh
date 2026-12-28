set -euo pipefail
sed '/^int main(int argc,char\*\*argv)/,$d' split.cpp >splitlib.inc
sed '/^int main(int argc,char\*\*argv)/,$d' allp.cpp >seedlib.inc
nice -n 16 g++ -O3 -std=c++20 testseeds.cpp -o testseeds
./testseeds
nice -n 16 python3 cohorts.py 2>cohorts.log
cmp cohorts.json reference/cohorts.json
