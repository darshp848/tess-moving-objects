import os
for k in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(k, '1')          # before numpy is loaded: four processes with four threads each made the first fields four times slower
