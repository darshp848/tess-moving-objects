P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
fld(){ n=$(printf s%04d_%d_%d $1 $2 $3); d=data/$n; rm -f $d/peaks_$4_fwd.json $d/peaks_$4_rev.json; [ "$5" = new ] && rm -f $d/t_$4.json $d/depth_$4.json; suf=; [ $4 = slow ] && suf=_slow; rm -f results/part-gates/$n$suf.json results/part-gates/${n}_$4_*.png; $P -c "
from search import field; field.main($1,$2,$3,'gates',keep=True,mode='$4',dep=True)" 2>&1 | grep -E "FIELD|PEAK|KNOWN|Error|line"; echo "-- $1 $2 $3 $4 done $(date +%T)"; }
inj(){ d=$1; m=$2; $P -c "
from search import inject,clean,stack
inject.run('data/$d','$m',400,seed=11,mags=(20.5,23.0)); clean.run('data/$d','$m','cube_inj.npy',tag='_inj'); stack.run('data/$d','$m',(1,),tag='_inj')" | tail -1; mkdir -p results/gates; $P -m search.evaluate data/$d $m | tee results/gates/injection_${d}_$m.txt; rm -f data/$d/*_inj.npy; }
fld 23 1 2 slow; fld 19 1 1 slow new; fld 19 1 4 slow new; fld 19 1 2 fast; fld 23 1 2 fast; echo READYPOINT
fld 19 1 1 fast new; inj s0023_1_2 slow; inj s0019_1_2 fast; inj s0023_1_2 fast; fld 19 1 4 fast new; fld 19 1 2 slow new; inj s0019_1_2 slow
echo END
