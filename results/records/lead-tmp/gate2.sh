P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
one(){ d=$1; m=$2; echo "== $d $m $(date +%T)"; rm -f data/$d/peaks_${m}_*; [ -f data/$d/.ok_$m ] || { $P -m search.clean data/$d $m | tail -1; touch data/$d/.ok_$m; }; $P -m search.stack data/$d $m|tail -1; $P -m search.report data/$d $m > results/gates/${d}_$m.txt; }
touch data/s0023_1_2/.ok_fast
one s0023_1_2 fast; one s0019_1_2 fast; one s0019_1_4 slow; one s0019_1_1 slow; one s0023_1_2 slow; one s0019_1_4 fast; one s0019_1_2 slow; echo END
