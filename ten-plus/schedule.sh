set -euo pipefail
export LC_ALL=C
b="$1"
nice -n 16 python3 groups.py <"$b.txt" |sort -u >"$b-group.txt"
nice -n 16 ./layer 300 45 <"$b-group.txt" >"$b-a.txt" 2>"$b-a.log"
nice -n 16 ./layer 20000 200 <"$b-a.txt" >"$b-b.txt" 2>"$b-b.log"
nice -n 16 ./layer 350000 900 <"$b-b.txt" >"$b-c.txt" 2>"$b-c.log"
tail -1 "$b-a.log"
tail -1 "$b-b.log"
tail -1 "$b-c.log"
wc -l "$b-c.txt"