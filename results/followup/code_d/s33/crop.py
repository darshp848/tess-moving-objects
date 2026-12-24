"""Cuts larger cutouts down to the common half size, so that several sets can be fitted together.  crop.py NAME OUT [half]"""
import run, sys, numpy as np
from zs import D0
D = dict(np.load(D0 / f'cut_{sys.argv[1]}.npz')); H = int(sys.argv[3]) if len(sys.argv) > 3 else 100
np.savez(D0 / f'cut_{sys.argv[2]}.npz', **{k: (v[:, (c := v.shape[1] // 2) - H:c + H + 1, c - H:c + H + 1] if v.ndim == 3 else v) for k, v in D.items()})
