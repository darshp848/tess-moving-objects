cd /home/user/tess-moving-objects; P=/home/user/venv/bin/python; d=data/s0023_1_2; rm -f $d/peaks_slow* $d/t_slow.json $d/depth_slow.json results/part-gates/s0023_1_2_slow*
$P -c "
from search import field; field.main(23,1,2,'gates',keep=True,mode='slow',dep=True)" 2>&1 | grep -E "FIELD|PEAK|KNOWN|Error|line"
