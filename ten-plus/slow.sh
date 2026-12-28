set -euo pipefail
export LC_ALL=C
cat g96-*-a.txt |sort -u|comm -23 - <(cat large-group.txt new96-group.txt|sort -u) >deep.txt
wc -l deep.txt
split -l 400 -d deep.txt d96-
for f in d96-??; do
 nice -n 16 ./layer 20000 200 <$f >$f-retry.txt 2>$f.log
 tail -1 $f.log
done
cat d96-??-retry.txt >deep-b.txt
nice -n 16 ./layer 350000 900 <deep-b.txt >deep-c.txt 2>deep-c.log
tail -1 deep-c.log
