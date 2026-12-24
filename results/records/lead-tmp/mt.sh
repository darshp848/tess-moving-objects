P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects; export TESS_MASK_V=21.5 TESS_TRACK_V=21.5
rm -f known/s0009_c1_ccd3.json; echo "start $(date +%T)"; $P -m search.load 9 1 3 > data/load_mt.log 2>&1
$P -c "
from search import field
field.main(9,1,3,'masktest',keep=True,mode='fast',dep=False)" 2>&1 | grep -E "mask|FIELD|PEAK|KNOWN|Error" | cut -c1-300; echo "done $(date +%T)"
