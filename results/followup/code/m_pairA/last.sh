#!/bin/bash
ulimit -v 3000000; export OMP_NUM_THREADS=1 MALLOC_ARENA_MAX=2; PY="nice -n 10 /home/user/venv/bin/python"; cd /home/user/pairA_data/code
$PY fixtime.py; $PY refit.py ../final.npz > ../final.log; cat ../final.log | cut -c1-330
$PY refit.py ../tmp/g.npz TESS > ../groundonly.log; $PY cmp.py ../tmp/g.npz TESS >> ../groundonly.log; grep "TESS JD" ../groundonly.log
for n in $($PY -c "import json; print(*sorted({g['key'][:10] for g in json.load(open('../ground.json'))}))"); do rm -f ../tmp/l.npz; $PY refit.py ../tmp/l.npz $n > ../tmp/l.log; $PY cmp.py ../tmp/l.npz $n; done > ../loo.log 2>&1; cat ../loo.log
$PY out.py > ../out.log 2>&1; cat ../out.log
