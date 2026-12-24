export OMP_NUM_THREADS=1 TESS_KNOWN_CACHE=/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s2/kc
P=/home/user/venv/bin/python
$P strip.py 44 1 4 j43.npy 80 > s44.log 2>&1 && $P sclean.py 44 1 4 j43.npy > c44.log 2>&1; $P k43.py 44 1 4 /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s2/kn > k44.txt 2>&1; $P smask.py 44 1 4 j43.npy > m44.txt 2>&1; $P ss5.py 44 1 4 j43.npy > ss44.txt 2>&1
