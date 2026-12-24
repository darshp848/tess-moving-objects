export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd /home/user/data/fu/s0006_1_4_fast_959_1071; P=/home/user/tess-moving-objects/results/followup/code_d/steps.py
python3 - <<'X'
import json; json.dump([r for r in json.load(open('archives.json'))['ztf']],open('list_near.json','w'))
X
nice -n 10 python3 $P orbit2.pkl near -45 45 && nice -n 10 python3 $P --fit orbit2.pkl orbit3.pkl near && nice -n 10 python3 $P orbit3.pkl season -140 -45.5 45.5 135
