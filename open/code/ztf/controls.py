"""Known objects as controls: JPL track seen from TESS, nine points of a sector with 12 arcsec error each (seeded), then the same cloud class."""
import sys, os, json, numpy as np, cloud; sys.path.insert(0, os.environ['S'] + '/wt/lead/tools/b'); import archives
from search import known
K = dict(K1=('248835', 19, 58815.3, 58840.6), K2=('79360', 48, 59607.4, 59635.), K3=('308379', 19, 58815.3, 58840.6))       # name, sector, first and last MJD of the sector
def make(no, seed=5, n=3000, cseed=0, **k):
    nm, sec, a, b = K[no]; f = os.environ['S'] + f'/ztf/{no}.json'
    if not os.path.exists(f):
        t = np.linspace(a, b, 9); q = archives.jpl_radec(nm, t - 69.184 / 86400, center='500@-95'); json.dump(dict(t=(t - 56999.5).tolist(), ra=q[:, 0].tolist(), dec=q[:, 1].tolist(), V=float(q[4, 4])), open(f, 'w'))
    q = json.load(open(f)); g = np.random.default_rng(seed).normal(0, 12 / 3600, (2, 9)); d = np.array(q['dec'])
    return cloud.Cloud(no, n=n, track=dict(no=no, name=nm, z=9.5, V=q['V'], track=dict(btjd=q['t'], ra=(np.array(q['ra']) + g[0] / np.cos(np.radians(d))).tolist(), dec=(d + g[1]).tolist())), sector=sec, seed=cseed, **k)
def truth(no, t): q = archives.jpl_radec(K[no][0], t, center='I41@399'); return q[:, 0], q[:, 1]
if __name__ == '__main__':
    import zl
    for no in K:
        C = make(no); t = np.array([C.mjd0 - 20, C.mjd0, C.mjd0 + 20]); R, D = truth(no, t); print(no, K[no], 'V', C.o['V'], C.mjd0)
        for i in range(3): ra, de, x, y = zl.mid(C, t[i]); print(' truth from middle %.1f %.1f' % (((R[i] - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600, (D[i] - de) * 3600), 'cloud 1s %.1f %.1f' % (x.std(), y.std()))
        L = zl.list_(C, 32, step=8.); json.dump(L, open(os.environ['S'] + f'/ztf/lists/{no}_32.json', 'w')); print(no, len(L), flush=True)
