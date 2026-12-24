"""Nearest known orbits to a fitted one: by elements (MPCORB + supplement of worker D) . known_el.py a e i node peri r"""
import sys, numpy as np
z = np.load('/root/work/kd/objects.npz', allow_pickle=True)
if len(sys.argv) < 3: print({k: (z[k].shape, z[k][:2]) for k in z.files}); sys.exit()
