cd /home/user/tess-moving-objects; P=/home/user/venv/bin/python; d=s0019_1_1
$P -m search.stack data/$d fast; mkdir -p results/gates; $P -m search.report data/$d fast > results/gates/${d}_fast.txt
$P -c "
from search import inject,clean,stack
inject.run('data/$d','fast',400,seed=11,mags=(20.5,23.0)); clean.run('data/$d','fast','cube_inj.npy',tag='_inj'); stack.run('data/$d','fast',(1,),tag='_inj',top=24)"
