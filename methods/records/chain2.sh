cd /home/user/tess-moving-objects
python3 /home/user/runs/fast.py data/s0073_1_3 2
while ! grep -q "FIELD READY data/s0086" /home/user/logs/chain.log; do sleep 5; done
python3 /home/user/runs/fast.py data/s0086_1_4 2; rm -f data/s0086_1_4/[ND]_fast.npy
while ! grep -q CHAINDONE /home/user/logs/chain.log; do sleep 5; done
python3 /home/user/runs/fast.py data/s0073_1_4 3; rm -f data/s0073_1_4/[ND]_fast.npy
python3 -m search.load 59 1 1; python3 /home/user/runs/fast.py data/s0059_1_1 4; python3 /home/user/runs/one.py data/s0059_1_1
echo CHAIN2DONE
