"""Pairs (and more) of passing DECam sources from different exposures that fit one orbit with the TESS track. linkdec.py NO [snmin]"""
import sys, json, os, itertools, numpy as np, cloud, orbfit
def nights(J, key='pass', snmin=5.):
    return [[(o['mjd'], o['ra'], o['dec'], .2, 'decam', o) for o in e[key] if o['sn'] >= snmin] for e in J['exposures']]
def quick(C, a, b):
    """chi2 of a pair in the cloud's own four-dimensional spread: throws away most pairs before the full fit."""
    x = []; 
    for o in (a, b):
        ra, de = C.places(o[0], o[4]); c = np.cos(np.radians(o[2])); x += [np.c_[((ra - o[1] + 180) % 360 - 180) * c * 3600, (de - o[2]) * 3600]]
    X = np.hstack(x); m = X.mean(0); V = np.cov(X.T) + np.eye(4) * .3; return float(m @ np.linalg.solve(V, m))
def run(no, J=None, C=None, snmin=5., log=print, qmax=25., lim=.01):
    J = J or json.load(open(f"{os.environ['OPEN_WORK']}/dec/{no}.json")); C = C or cloud.Cloud(no, n=8000, span=80); N = nights(J, snmin=snmin); out = []
    for i, j in itertools.combinations(range(len(N)), 2):
        for a in N[i]:
            for b in N[j]:
                if abs(a[0] - b[0]) < .003: continue
                q = quick(C, a, b)
                if q > qmax: continue
                f = orbfit.fit(C, [a[:5], b[:5]])
                if f['prob'] < lim or f['bound'] > 1.02: continue
                out.append(dict(pair=[a[5], b[5]], q=round(q, 1), chi=round(f['chi'], 1), prob=round(f['prob'], 3), el=f['el'], nights=int(abs(a[0] - b[0]) > .5), f=f))
    if log:
        log(no, C.o['name'], 'passing per exposure', [len(n) for n in N], 'pairs that fit', len(out))
        for o in out: a, b = o['pair']; log('   ', a['chip'], round(a['mjd'], 3), a['band'], a['sn'], a['magpk'], '|', b['chip'], round(b['mjd'], 3), b['band'], b['sn'], b['magpk'], 'chi2', o['chi'], 'p', o['prob'], {k: o['el'][k] for k in ('a', 'e', 'i', 'q', 'r')}, flush=True)
    return out
if __name__ == '__main__':
    for k in sys.argv[1:]: run(k)
