cd /home/user/rev; export CROSS_RAD=3 CROSS_ALL=1 CROSS_ZMIN=7.5 CROSS_OUT=cross3 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
for f in "20 1 2" "12 1 4" "31 1 3" "27 1 3" "19 1 3"; do nice -n 15 /home/user/venv/bin/python -u review/reversed/crossing.py $f; done
