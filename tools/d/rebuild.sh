#!/bin/bash
# Load and clean one finished field again and compute orbit cloud and sectors for a peak: rebuild.sh FIELD S C K X Y [MODE]
m=${7:-fast}; cd /home/user/run; export SUPP=/home/user/data/supp.json ITF=/home/user/data/mpc/itf.txt.gz L=/home/user/data/logs/rebuild_$1_$m.log
python3 -u -c "
from search import load, clean
d = load.main($2, $3, $4); clean.run(d, '$m')" > $L 2>&1
cp data/small/$1/peaks_* data/$1/
(cd /home/user/fu; timeout 900 python3 -u -m search.followup /home/user/run/data/$1 $m $5 $6 /home/user/data/fu/$1_${m}_${5%.*}_${6%.*} orbit sectors) >> $L 2>&1
python3 -c "from search import field; field.tidy($2, $3, $4)"
