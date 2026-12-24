P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
until grep -q "^loaded\|Error" data/load73.log; do sleep 5; done
$P -c "
from search import field; field.main(73,1,3,'epoch2',keep=True,mode='slow',dep=False)" > data/f73.log 2>&1
rm -f data/s0073_1_3/cube.npy
$P -c "
from search import inject,clean,stack
inject.run('data/s0019_1_2','fast',150,seed=21,mags=(20.5,21.5),backward=True,delta=(12,21)); clean.run('data/s0019_1_2','fast','cube_inj.npy',tag='_inj'); stack.run('data/s0019_1_2','fast',(1,),tag='_inj')" > data/back.log 2>&1
$P -m search.evaluate data/s0019_1_2 fast > results/gates/injection_s0019_1_2_backward.txt 2>&1; rm -rf data/s0019_1_2
$P - <<'Q' > /tmp/partA.txt
import pandas as pd
d=pd.read_csv('FIELDS.csv')
for r in d[d.part=='A'].itertuples(): print(r.sector,r.cam,r.ccd)
Q
while read s c k; do
 [ $(date +%H%M) -ge 1815 ] && break
 n=$(printf s%04d_%d_%d $s $c $k); [ -f results/part-a/${n}_slow.json ] && continue
 [ -f /tmp/PAUSE ] && while [ -f /tmp/PAUSE ]; do sleep 10; done
 echo "== $s $c $k $(date +%T)"; $P -m search.field $s $c $k a > data/run_$n.log 2>&1; grep -E "FIELD|PEAK|Error|only" data/run_$n.log | cut -c1-260
done < /tmp/partA.txt
echo END
