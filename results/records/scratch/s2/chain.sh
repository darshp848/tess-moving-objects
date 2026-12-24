export OMP_NUM_THREADS=1
/home/user/venv/bin/python strip.py 2 1 3 known.json 25 > s2.log 2>&1 && /home/user/venv/bin/python shape.py 2 1 3 known.json > shape.txt 2>&1
/home/user/venv/bin/python strip.py 43 2 1 post2.npy > s43.log 2>&1 && /home/user/venv/bin/python sclean.py 43 2 1 post2.npy > c43.log 2>&1
/home/user/venv/bin/python nsc.py post2.npy -480 430 nsc2.json > nsc2.txt 2>&1
