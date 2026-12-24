P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
until [ -f results/part-a/s0005_1_4_slow.json ]; do sleep 3; done; sleep 15
echo "load $(date +%T)"; $P -m search.load 73 1 4 > data/load734.log 2>&1; echo "loaded $(date +%T)"
$P -c "
from search import field
field.main(73,1,4,'epoch2',keep=True,mode='slow',dep=False); field.main(73,1,4,'epoch2',keep=True,mode='fast',dep=False)" 2>&1 | grep -E "FIELD|PEAK|KNOWN|Error" | cut -c1-300
rm -f data/s0073_1_4/cube.npy; echo "done $(date +%T)"
