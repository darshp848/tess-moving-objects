export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd /home/user/data/fu/s0006_1_4_fast_959_1071; P=/home/user/tess-moving-objects/results/followup/code_d/steps.py
nice -n 10 python3 $P --fit orbit4.pkl orbit5.pkl near season season2 > fit5.log 2>&1 && nice -n 10 python3 $P orbit5.pkl season3 560 900 > season3.log 2>&1
