"""Share of int8 values that differ between two cleaned cubes, and by how much.  python -m speed.equal_cubes DIR_A DIR_B MODE"""
import sys, numpy as np
from pathlib import Path
a, b, m = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
for q in 'ND':
    A, B = np.load(a / f'{q}_{m}.npy', mmap_mode='r'), np.load(b / f'{q}_{m}.npy', mmap_mode='r'); h = np.zeros(256, int)
    for k in range(3, len(A), 25): h += np.bincount(np.abs(A[k].astype(int) - B[k]).ravel(), minlength=256)
    print(m, q, 'differ by 1: %.5f, by 2 to 5: %.2e, by more: %.2e, largest %d' % (h[1] / h.sum(), h[2:6].sum() / h.sum(), h[6:].sum() / h.sum(), np.nonzero(h)[0].max()))
