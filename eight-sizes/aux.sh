set -euo pipefail
mkdir -p forty
nice -n 10 ./aux 40 8 2 2 >forty/thirds.txt 2>forty/thirds.log
nice -n 10 ./old forty/thirds-trail.txt <forty/thirds.txt >forty/thirds-left.txt 2>forty/thirds-test.log
tail -4 forty/thirds-test.log
for j in 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18;do
 nice -n 12 ./fast 40 8 $j $j 2>forty/fast$j.log | gzip -1 >forty/fast$j.bin.gz
 tail -1 forty/fast$j.log
 gzip -dc forty/fast$j.bin.gz | nice -n 10 ./sim2 $j 180 38 >forty/rest$j.bin 2>forty/rest$j.log
 tail -1 forty/rest$j.log
 nice -n 10 ./sim4 $j 5000 90 <forty/rest$j.bin >forty/maybe$j.bin 2>forty/deep$j.log
 tail -1 forty/deep$j.log
done
(cd forty;python3 ../finish.py >finish.log)
nice -n 10 ./old forty/trail.txt <forty/terminal.txt >forty/left.txt 2>forty/old.log
wc -l forty/terminal.txt forty/left.txt