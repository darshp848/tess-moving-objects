"""Peak 2: joint TESS posterior of three sectors (lead's code), then all ZTF seasons on one orbit with a prediction test."""
import search, json, pickle, sys, os, numpy as np
from pathlib import Path
from search import orbit, joint, stack, followup as f
O = Path('/home/user/runs/p2')


def hit(d, x, y): return min((h for v in json.load(open(d + '/peaks_fast_fwd.json')).values() for h in v['hits']), key=lambda h: np.hypot(h['x'] - x, h['y'] - y))


def convert(F1, h, S1):
    """Orbits of the line fit (peak2_orbit.pkl) as parameters of the lead's Model, with a check by orbit.pack."""
    sys.path.insert(0, 'methods/linktool'); import link; from search import known
    o = pickle.load(open('/home/user/runs/peak2_orbit.pkl', 'rb')); M = orbit.Model(F1, h['x'], h['y']); fr = S1['frame']; P = []
    for p in o['orbits']:
        rho = 1 / p[4]; u = p[0] * o['F'][0] + p[1] * o['F'][1] + o['F'][2]; x = o['o0'] + rho * u; v = rho * (p[2] * o['F'][0] + p[3] * o['F'][1]) + rho * p[5] * u; jd = o['t0'] - rho / link.C; g = np.array([0, 0, 0, 0, np.log(rho), 0.])
        for _ in range(3):
            T = float(np.ravel(orbit.pack(fr, g[None], np.zeros(1))['jd'])[0]); X = link.propagate(x, v, o['t0'], np.array([T + o['t0'] - jd]), link.PT[0], link.PP, link.MASS)[0]; s, sv = [z[0] for z in known.sun_state(T)]; X, V = X[:3] - s, X[3:] - sv; D = X - M.R0; d = D @ M.n; a, b = D @ M.e / d, D @ M.q / d; w = (V - M.V0) / d; k = w @ M.n; g = np.array([a, b, w @ M.e - k * a, w @ M.q - k * b, np.log(d), k])
        P.append(g)
    P = np.array(P); q = orbit.pack(fr, P[:3], np.zeros(3)); print('check of the conversion: a', q['el']['a'], 'e', q['el']['e'], flush=True); r = np.random.default_rng(0); return P[r.integers(len(P), size=20000)] + r.normal(size=(20000, 6)) * P.std(0) * .3


if __name__ == '__main__':
    if not (O / 'joint.pkl').exists():
        F = [stack.Field(d, 'fast') for d in ('data/s0019_1_2', 'data/s0073_1_4', 'data/s0059_1_1')]; h1 = min(json.load(open('results/part-gates/s0019_1_2.json'))['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - 848, h['y'] - 803)); H = [h1, hit('data/s0073_1_4', 418, 1790), hit('data/s0059_1_1', 622, 2007)]
        S1 = orbit.posterior(F[0], h1, n=1000, steps=1500); print('S19 only', S1['summary'].get('r'), flush=True); S2 = dict(S1, chain=convert(F[0], h1, S1)); S = joint.posterior(F, H, S2); pickle.dump((h1, S), open(O / 'joint.pkl', 'wb')); print(json.dumps(S['summary'], default=str), flush=True)
    h, S = pickle.load(open(O / 'joint.pkl', 'rb')); C = f.Cloud(S, lo=-650, hi=1950); l = O / 'list.json'
    if not l.exists(): R, bad = f.ztf_years(C); json.dump(R, open(l, 'w')); print('images', len(R), 'no answer', bad, flush=True)
    R = json.load(open(l)); k = {}; Q = []
    for r in sorted(R, key=lambda r: -r['maglim']):
        n = (int(r['mjd']), r['filt']); k[n] = k.get(n, 0) + 1
        if k[n] <= 4: Q.append(r)
    Q = sorted(Q, key=lambda r: r['mjd']); print('after the limit per night', len(Q), 'nights', len({int(r['mjd']) for r in Q}), flush=True); D = f.ztf_cutouts(C, Q, O / 'cut.npz'); r, p = f.ztf_years_test(S, D); json.dump(r, open(O / 'years.json', 'w')); pickle.dump(p, open(O / 'orbit_ztf.pkl', 'wb')); print(json.dumps(r), flush=True)
