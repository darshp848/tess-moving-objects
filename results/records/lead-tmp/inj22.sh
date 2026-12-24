P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects; d=data/$1; t=$2
until [ -f results/part-a/$3_slow.json ]; do sleep 5; done; sleep 20
go(){ rm -f $d/peaks_$1_inj*.json $d/*_inj.npy; $P -c "
from search import inject,clean,stack
inject.run('$d','$1',$2,seed=$3,mags=($4,$5)$6); clean.run('$d','$1','cube_inj.npy',tag='_inj')
stack.run('$d','$1',(1,),tag='_inj')" 2>&1 | tail -1; $P -m search.evaluate $d $1 | sed 's/^missed.*//' > results/gates/injection_$t\_$7.txt; sed -n 2,20p results/gates/injection_$t\_$7.txt; }
go fast 400 31 20.5 23.0 "" fast; go fast 200 32 20.5 22.0 ",backward=True,delta=(12,21)" backward; go slow 400 33 20.5 23.0 "" slow
rm -rf $d; rm -f /tmp/PAUSE; echo INJEND
