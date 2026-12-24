export OMP_NUM_THREADS=1
cp ts44_1_4/track.npy t44.npy; rm -f ts44_1_4/bins.jsonl ts44_1_4/meta.json ts44_1_4/cube.npy
/home/user/venv/bin/python strip.py 44 1 4 j21.npy 45 > s44b.log 2>&1; /home/user/venv/bin/python flux44.py 44 1 4 j21.npy > flux44.txt 2>&1; rm -f ts44_1_4/*.npy
