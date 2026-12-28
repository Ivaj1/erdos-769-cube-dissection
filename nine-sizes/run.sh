#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset EXPANSION BLOCK PYTHONOPTIMIZE
cd "$(dirname "$0")"
source ./inputs.sh
dest="$(mktemp -d -p "${TMPDIR:-/tmp}" 769.XXXXXXXX)"
echo "Scratch: $dest"
cp *.sh *.cpp *.py cases.txt eventexample.txt "$dest"/
cp -r ../eight-sizes "$dest"/base
cp -r ../seven-sizes "$dest"/base/prior
cp independent-audit/complement_check.py "$dest"/
cp -r official "$dest"/
ln -s "$PWD"/logs "$dest"/counts
ln -s "$PWD"/reference "$dest"/reference
ln -s "$PWD"/streams "$dest"/streams
cd "$dest"
bash setup.sh
bash tables.sh
bash more.sh
bash seedcheck.sh
if [ "${1:-scale}" = scale ];then exit 0;fi
if [ "$1" = low ] || [ "$1" = nine ];then bash low.sh;fi
if [ "$1" = low ];then exit 0;fi
nice -n 16 g++ -O3 -std=c++20 official/qs9.cpp -o layer
nice -n 16 g++ -O3 -std=c++20 base/verify.cpp -o verify
case "$1" in
  schedules) nice -n 16 python3 census.py verify ;;
  nine)
    nice -n 16 g++ -std=c++20 -O3 allp.cpp -o allp
    bash allp.sh 3 9 14 15 18 43 44 45 46 84 85 86
    python3 "$here/independent-audit/coverage.py" "$here" "$PWD" |tee coverage.log
    cmp coverage.log reference/coverage.log
    nice -n 16 python3 census.py check ;;
  mixed-schedules) nice -n 16 python3 streams.py verify
    python3 complement_check.py |tee complement.log
    cmp complement.log reference/complement.log ;;
  *) echo "usage: bash run.sh [scale|low|schedules|nine|mixed-schedules]";exit 2 ;;
esac
bash twomore.sh
