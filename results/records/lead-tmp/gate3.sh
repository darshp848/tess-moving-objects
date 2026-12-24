P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
fld(){ d=data/$(printf s%04d_%d_%d $1 $2 $3); rm -f $d/peaks_$4* $d/t_$4.json $d/depth_$4.json; $P -c "
from search import field; field.main($1,$2,$3,'gates',keep=True,mode='$4',dep=True)" 2>&1 | grep -E "FIELD|PEAK|KNOWN|Error|line"; echo "-- $1 $2 $3 $4 done $(date +%T)"; }
inj(){ d=$1; $P -c "
from search import inject,clean,stack
inject.run('data/$d','fast',400,seed=11,mags=(20.5,23.0)); clean.run('data/$d','fast','cube_inj.npy',tag='_inj'); stack.run('data/$d','fast',(1,),tag='_inj')" | tail -1; $P -m search.evaluate data/$d fast | tee results/gates/injection_${d}_fast.txt; rm -f data/$d/*_inj.npy; }
rm -rf results/gates/* results/part-gates
fld 19 1 2 fast; inj s0019_1_2; fld 23 1 2 fast; inj s0023_1_2
fld 23 1 2 slow; fld 19 1 1 slow; fld 19 1 4 slow; fld 19 1 1 fast; fld 19 1 4 fast; fld 19 1 2 slow
echo END
