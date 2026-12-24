export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd /home/user/data/fu/s0006_1_4_fast_959_1071; P=/home/user/tess-moving-objects/results/followup/code_d
nice -n 10 python3 $P/refit.py && nice -n 10 python3 $P/steps.py --fit orbit2.pkl orbit3.pkl near
