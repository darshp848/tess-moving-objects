"""Predicted place of each peak and control in every DECam exposure listed by explist.py. Saves the clouds. No pixels."""
import json, pickle, sys, numpy as np, cloud as c
sys.path.insert(0, '/root/work/fu13/b/tools/b'); import archives as A
from explist_ctl import CTL
from search import known
A.SITES['ctio'] = (-30.16606, -70.81489, 2215.)
def site(jd):
    m = jd - 2400000.5 - 69.184 / 86400; return known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU + A.topo('ctio', (float(m),))[0]
if __name__ == '__main__':
    L = json.load(open('/root/work/fu13/exp.json')); out = {}
    for k, (n, x, s) in {**c.PEAKS, **CTL}.items():
        t, h = c.track(n, x); S = c.cloud(s, t, n=4000); im = {}
        for r in L[k]:
            if 'DECam' in r['tel']: im.setdefault(r['image'][:17], r)
        im = sorted(im.values(), key=lambda r: r['mjd']); P = c.places(S, [r['mjd'] + 2400000.5 + 69.184 / 86400 for r in im], site); pickle.dump((S, [(r['image'][:17], r['mjd'], r['filt'], p) for r, p in zip(im, P)]), open(f'/root/work/fu13/{k}.pkl', 'wb'))
        for r, (ra, de) in zip(im, P):
            a, d = np.median(ra), np.median(de); X = np.array([(ra - a) * np.cos(np.radians(d)), de - d]) * 3600; C = np.cov(X) + 4 * np.eye(2); w = np.linalg.eigvalsh(C)**.5
            print(k, r['image'][:17], '%.5f' % r['mjd'], r['filt'], 'RA %.5f Dec %.5f' % (a, d), '1 sigma E %.1f N %.1f corr %.2f, axes %.1f x %.1f arcsec' % (*np.sqrt(np.diag(C)), C[0, 1] / np.sqrt(C[0, 0] * C[1, 1]), w[1], w[0]), '95%% area %.0f sq arcsec' % (np.pi * 5.99 * w[0] * w[1]), flush=True)
