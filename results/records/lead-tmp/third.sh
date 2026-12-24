cd /home/user/tess-moving-objects; P=/home/user/venv/bin/python; export PYTHONPATH=.
until grep -q "^done s0086" data/chain.log; do sleep 5; done; rm -f data/s0086_1_3/[ND]_*.npy; bash /tmp/ci.sh "Second epoch S86 1-3" >/dev/null
for f in "100 1 2" "101 1 4"; do set -- $f; n=$(printf s%04d_%d_%d $1 $2 $3)
 until [ $(df --output=avail -BG . | tail -1 | tr -dc 0-9) -ge 16 ]; do sleep 20; done
 echo "load $n $(date +%T)"; $P -m search.load $f > data/load_$n.log 2>&1; $P results/followup/code/s11/third_test.py inject $f || { echo INJFAIL; exit 1; }; $P -c "
from search.known import load_known; load_known(*map(int,\"$f\".split()))
from search import clean; clean.run('data/$n','fast')"; rm -f data/$n/cube.npy; echo "cleaned $n $(date +%T)"; done
$P results/followup/code/s11/third_test.py test; echo THIRDEND
