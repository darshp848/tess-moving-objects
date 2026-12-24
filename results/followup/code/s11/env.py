import os,sys
for k in ('OPENBLAS_NUM_THREADS','NUMBA_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
sys.path.insert(0,'/home/user/tess-moving-objects'); sys.path.insert(0,'/home/user/tess-moving-objects/tools/b')
from pathlib import Path
SC=Path('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s11')
from search import geom,load,clean,prf,stack,orbit,known
geom.ROOT=SC
from search.clib import L
L.omp_set_num_threads(1)
import numpy as np, json, pickle
D=Path('/dev/shm/s11/s0011_1_4')
HIT=json.load(open(SC/'hit.json'))
