P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
while read s c k; do
 [ $(date +%H%M) -ge 1800 ] && break
 n=$(printf s%04d_%d_%d $s $c $k); [ -f results/part-a/${n}_slow.json ] && continue
 until [ ! -f /tmp/PAUSE ] && { [ -f data/$n/cube.npy ] || [ $(df --output=avail -BG . | tail -1 | tr -dc 0-9) -ge 19 ]; }; do sleep 10; done
 echo "== $s $c $k $(date +%T)"; $P -m search.field $s $c $k a > data/run_$n.log 2>&1; grep -E "FIELD|PEAK|Error|only" data/run_$n.log | cut -c1-260
done < /tmp/partA.txt
echo END
