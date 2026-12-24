cd /home/user/tess-moving-objects
for f in "59 1 4" "86 1 4" "73 1 4"; do
 set -- $f; d=data/s00$1_$2_$3
 [ -f $d/meta.json ] || python3 -m search.load $1 $2 $3
 [ -f $d/peaks_slow_rev.json ] || python3 /home/user/runs/one.py $d
 echo "FIELD READY $d"
done
echo CHAINDONE
