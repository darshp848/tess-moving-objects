#!/bin/sh
# after a sector is loaded: real images (clean, list), then planted images (clean, list, standard search)
export OMP_NUM_THREADS=1
for s in "59 s0059_1_4" "73 s0073_1_3"; do set -- $s
  while [ ! -f data/$2/meta.json ]; do sleep 5; done
  python -m three.run prep $1 > log/prep$1.txt 2>&1 && python -m three.plant inject $1 > log/inj$1.txt 2>&1 && python -m three.run prep $1 _inj > log/prep$1inj.txt 2>&1 && rm -f data/$2/cube_inj.npy
  echo "$(date -u) done $1" >> log/queue.txt
done
