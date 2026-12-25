"""Shared settings of the TESS part of session open-1: where scratch files go, chip lists, small helpers."""
import os, sys, json, time, numpy as np
from pathlib import Path
SC = Path(os.environ['S']) / 'tess'; R = Path(os.environ['R']); DATA = SC / 'data'
from search import known, geom, load, prf, clean, stack, orbit, inject
known.OUT = SC / 'known'; geom.ROOT = SC; load.ROOT = DATA; prf.ROOT = SC / 'prf'
ZP, VT = inject.ZP, inject.VT
P1 = [(45,2,1),(45,2,4),(45,2,2),(46,1,2),(42,3,1),(43,2,2),(70,4,2),(44,4,2),(42,4,1)]
def flux(V): return 10 ** (-.4 * (np.asarray(V) - VT - ZP))
def vmag(f): return ZP + VT - 2.5 * np.log10(np.maximum(f, 1e-3))
