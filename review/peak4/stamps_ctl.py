"""Control for the fit freedom: early stamps centred 60" east and 45" north of the orbit (empty sky moving with the object)."""
import numpy as np, lib, stamps
from concurrent.futures import ProcessPoolExecutor
g = np.arange(-30, 30.01, .5); E, N = np.meshgrid(g, g)
def one(x):
    z = lib.load(x)
    if z is None: return None
    ra0, de0 = float(z['ra0']), float(z['de0']); de1 = de0 + 45 / 3600; ra1 = ra0 + 60 / 3600 / np.cos(np.radians(de0))
    a, b = lib.read(z, ra1 + E / 3600 / np.cos(np.radians(de1)), de1 + N / 3600, x['filt'])
    if b[60, 60] <= 0: return None
    return a.astype('f4'), b.astype('f4'), (float(z['tmid']), ra1, de1, float(z['n']), float(z['seeing']), float(z['badfrac']))
if __name__ == '__main__':
    L = [x for x in lib.images() if x['obsjd'] < lib.SPLIT]
    with ProcessPoolExecutor(2) as ex: R = [r for r in ex.map(one, L, chunksize=20) if r is not None]
    np.savez(lib.W + 'stamps_ctl.npz', psi=np.array([r[0] for r in R]), phi=np.array([r[1] for r in R]), meta=np.array([r[2] for r in R])); print('control stamps', len(R))
