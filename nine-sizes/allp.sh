set -euo pipefail
for name in "$@";do
   case "$name" in
      4[3456]|8[456]) j=${name:0:1};h=${name:1:1} ;;
      *) j="$name";h=0;;
   esac
   nice -n 16 ./allp "$j" "$h" 0 2>p$name.log |gzip -1 >p$name.gz
   tail -2 p$name.log
   gzip -dc p$name.gz| nice -n 16 ./verify 47 9 $j >vp$name.log
   gzip -dc p$name.gz| nice -n 16 ./layer $j 300 45 >xp$name.bin 2>xp$name.log
   nice -n 16 ./layer $j 20000 200 <xp$name.bin >yp$name.bin 2>yp$name.log
   nice -n 16 ./layer $j 350000 900 <yp$name.bin >zp$name.bin 2>zp$name.log
   tail -1 zp$name.log
done
