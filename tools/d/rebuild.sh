#!/bin/bash
# Load and clean one finished field again (fast range) and compute orbit cloud and sectors for a peak: rebuild.sh [FIELD S C K X Y]
set -- ${@:-s0006_1_4 6 1 4 959.92 1071.87}
cd /home/user/run; export SUPP=/home/user/data/supp.json ITF=/home/user/data/mpc/itf.txt.gz
python3 -u -c "
from search import load, clean
d = load.main($2, $3, $4); clean.run(d, 'fast')" > /home/user/data/logs/rebuild_$1.log 2>&1
cp data/small/$1/peaks_* data/$1/
(cd /home/user/fu; timeout 900 python3 -u -m search.followup /home/user/run/data/$1 fast $5 $6 /home/user/data/fu/$1_fast_${5%.*}_${6%.*} orbit sectors) >> /home/user/data/logs/rebuild_$1.log 2>&1
python3 -c "from search import field; field.tidy($2, $3, $4)"
