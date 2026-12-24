P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
s=$1; c=$2; k=$3; n=$(printf s%04d_%d_%d $s $c $k)
echo "load $n $(date +%T)"; $P -m search.load $s $c $k > data/load_$n.log 2>&1
$P -c "
from search import field
field.main($s,$c,$k,'epoch2',keep=True,mode='slow',dep=False); field.main($s,$c,$k,'epoch2',keep=True,mode='fast',dep=False)" 2>&1 | grep -E "FIELD|PEAK|KNOWN|Error" | cut -c1-300
rm -f data/$n/cube.npy; echo "done $n $(date +%T)"
