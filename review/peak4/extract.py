"""Read every image of a set at the places an orbit predicts, with NO fitting.
usage: extract.py orbit.json set out [early|late|all]
Per image: (1) map of rigid east/north offsets +-10", step 0.25"; (2) control places: the track shifted along (a) and
across (c) the direction of motion, a, c on a 37.5" grid, 30" <= shift <= 300", each with a 7x7 patch of 0.5" steps;
(3) 300 scrambled reads: the image is read at its own predicted place plus the along-track displacement that ANOTHER image
(random permutation) would have for a time shift, scaled into 30"..300". Offsets are then incoherent between images.
For the year-shifted sets the cutouts are small: controls reach 60" only (grid 15")."""
import numpy as np, json, sys, lib, eph
from concurrent.futures import ProcessPoolExecutor
oj, st, out = sys.argv[1:4]; part = sys.argv[4] if len(sys.argv) > 4 else 'all'
J = json.load(open(oj)); state = J.get('state', J.get('barycentric_icrf_state_au_auday')); ep = J['epoch_jd_tdb']
SH = {'on': 0., 'yr-1': 365.25, 'yr+1': -365.25}[st]
L = [x for x in lib.images((st,)) if part == 'all' or (x['obsjd'] < lib.SPLIT) == (part == 'early')]
tm = np.array([x['obsjd'] + (.5 + x['exptime'] / 2) / 86400 for x in L]) + SH
O = eph.Orbit(state, ep, tm.min() - 10, tm.max() + 10)
def sky(t):
    tdb, ob = eph.observer(t); ra, de, _ = O.seen(tdb, ob); return ra, de
ra, de = sky(tm); r2, d2 = sky(tm + .05); r1, d1 = sky(tm - .05)
ve, vn = eph.off(r2, d2, r1, d1); sp = np.hypot(ve, vn); ue, un = ve / sp, vn / sp; rate = sp / .1      # arcsec/day
g = np.arange(-10, 10.01, .25); ME, MN = np.meshgrid(g, g)
step = 37.5 if st == 'on' else 15.; lim = (30., 300.) if st == 'on' else (15., 60.); q = np.arange(-lim[1], lim[1] + 1, step)
AC = np.array([(a, c) for a in q for c in q if lim[0] <= np.hypot(a, c) <= lim[1]]); p = np.arange(-1.5, 1.51, .5); PE, PN = np.meshgrid(p, p)
rng = np.random.default_rng(5); NSCR = 300; n = len(L); SE = np.empty((n, NSCR)); SN_ = np.empty((n, NSCR))
for k in range(NSCR):
    pm = rng.permutation(n); dt = rng.choice([-1, 1]) * rng.uniform(.5, 4.)
    ra3, de3 = sky(tm[pm] + dt); e, nn = eph.off(ra3, de3, ra[pm], de[pm]); m = np.hypot(e, nn); f = np.clip(m, lim[0], lim[1]) / m; SE[:, k] = e * f; SN_[:, k] = nn * f
def one(i):
    z = lib.load(L[i])
    if z is None: return None
    c = np.cos(np.radians(de[i])); rd = lambda E, N: lib.read(z, ra[i] + E / 3600 / c, de[i] + N / 3600, L[i]['filt'])
    m = rd(ME, MN)
    if m[1][40, 40] <= 0: return None
    CE = AC[:, 0, None, None] * ue[i] - AC[:, 1, None, None] * un[i] + PE; CN = AC[:, 0, None, None] * un[i] + AC[:, 1, None, None] * ue[i] + PN
    return np.array(m, 'f4'), np.array(rd(CE, CN), 'f4'), np.array(rd(SE[i], SN_[i]), 'f4')
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(one, range(n), chunksize=10))
    k = [i for i in range(n) if R[i] is not None]; print(out, 'listed', n, 'used', len(k), flush=True)
    np.savez(lib.W + out + '.npz', map=np.array([R[i][0] for i in k]), ctl=np.array([R[i][1] for i in k]), scr=np.array([R[i][2] for i in k]), AC=AC, t=tm[k] - SH, ra=ra[k], de=de[k], rate=rate[k], ue=ue[k], un=un[k],
             name=np.array([L[i]['name'] for i in k]), filt=np.array([L[i]['filt'] for i in k]), maglim=np.array([L[i]['maglim'] for i in k]), seeing=np.array([L[i]['seeing'] for i in k]), fcq=np.array(['%d_%d_%d' % (L[i]['field'], L[i]['ccd'], L[i]['qid']) for i in k]))
