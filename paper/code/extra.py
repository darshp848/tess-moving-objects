"""Extra numbers asked for by the AI reviewer of the draft: a of A19 and A13 with each night left out; H_r per year; aphelia; whether positions lie in the DES footprint is not computed."""
import csv, glob, json, os, sys
import numpy as np
import orbits as o
fit = json.load(open('orbits_fit.json')); print({k: (round(f['q'], 1), round(f['a'] * (1 + f['e']), 1)) for k, f in fit.items()})


def loo_a(name, only=None):
    f = fit[name]; obs = o.read(sorted(glob.glob(os.path.join(o.HERE, 'psv', f['trkSub'] + '*.psv')))); y = np.array(f['state'])
    if only: obs = o.sub(obs, np.array([only(q) for q in obs['rows']]))
    n = [o.night(q) for q in obs['rows']]; out = []
    for k in [None] + sorted(set(n)):
        y2, c2, x = o.fit(o.sub(obs, np.array([m != k for m in n])), y); J = o.numjac(lambda q: o.elements(q, o.GMTOT), y2); el = o.elements(y2, o.GMTOT); out.append((k, el[0], float(np.sqrt((J @ c2 @ J.T)[0, 0]))))
    a = np.array([r[1] for r in out[1:]]); print(name, 'all', out[0], 'range without one night %.3f..%.3f' % (a.min(), a.max()), 'largest', max(out[1:], key=lambda r: abs(r[1] - out[0][1])), flush=True)


if __name__ == '__main__':
    der = {}
    for name, f in fit.items():
        obs = o.read(sorted(glob.glob(os.path.join(o.HERE, 'psv', f['trkSub'] + '*.psv')))); T = obs['jd']; st = o.propagate(np.array(f['state']), o.T0, T); sun = o.SPL(T)[:, o.SUN]
        h = st[:, :3] - sun; d = st[:, :3] - obs['pos']; rh, dl = np.linalg.norm(h, axis=1), np.linalg.norm(d, axis=1); ph = np.rad2deg(np.arccos((h * d).sum(1) / rh / dl)); y = {}
        for q, r, e, p in zip(obs['rows'], rh, dl, ph):
            if q['mag'] and q['band'] in ('r', 'Pr', 'Sr', 'R'): m = float(q['mag']); y.setdefault(q['obsTime'][:4], []).append((m, m - 5 * np.log10(r * e) - .14 * p, r))
        print(name, {k: tuple(round(float(np.median([v[i] for v in w])), 2) for i in range(3)) + (len(w),) for k, w in y.items()}, 'phase max %.1f' % ph.max())
    loo_a('A19'); loo_a('A19', lambda q: '2018-01' < q['obsTime'] < '2020-03'); loo_a('A13'); loo_a('A36')
