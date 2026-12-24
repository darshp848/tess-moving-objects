"""Fine stamps (+-30", step 0.5", east right, north up) around the final-orbit place of every 'on' image. Early and held-out
images go to separate files so that the fit script cannot read the later ones."""
import numpy as np, sys, lib
from concurrent.futures import ProcessPoolExecutor
g = np.arange(-30, 30.01, .5); E, N = np.meshgrid(g, g)
def one(x):
    z = lib.load(x)
    if z is None: return None
    ra0, de0 = float(z['ra0']), float(z['de0'])
    a, b = lib.read(z, ra0 + E / 3600 / np.cos(np.radians(de0)), de0 + N / 3600, x['filt'])
    if b[60, 60] <= 0: return None
    return a.astype('f4'), b.astype('f4'), (float(z['tmid']), ra0, de0, float(z['n']), float(z['seeing']), float(z['badfrac']))
if __name__ == '__main__':
    L = lib.images(); print('listed with cutout', len(L), flush=True)
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(one, L, chunksize=20))
    for lab, sel in (('early', lambda t: t < lib.SPLIT), ('late', lambda t: t >= lib.SPLIT)):
        k = [i for i, r in enumerate(R) if r is not None and sel(r[2][0])]
        np.savez(lib.W + f'stamps_{lab}.npz', psi=np.array([R[i][0] for i in k]), phi=np.array([R[i][1] for i in k]), meta=np.array([R[i][2] for i in k]),
                 name=np.array([L[i]['name'] for i in k]), filt=np.array([L[i]['filt'] for i in k]), maglim=np.array([L[i]['maglim'] for i in k]))
        print(lab, len(k), 'used; dropped', sum(1 for i, r in enumerate(R) if r is None and sel(L[i]['obsjd'])), flush=True)
