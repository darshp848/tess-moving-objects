"""python -m search.test_orbit DIR DESIG [sectors...]   posterior from one cube, then compare with JPL in other sectors.

The JPL track of a known object only gives the start values (or a blind hit near it, if peaks_fast_fwd.json has one).
"""
import json, sys, numpy as np
from . import geom, known, orbit
from .clib import L
from .stack import Field


def start(F, z):
    A = np.array(z['track']); x, y = [float(np.interp(F.tref, A[:, 0], A[:, i])) for i in (1, 2)]; f = F.d / f'peaks_{F.mode}_fwd.json'
    if f.exists():
        H = [h for t in json.load(open(f)).values() for h in t['hits'] if np.hypot(h['x'] - x, h['y'] - y) < 6 and np.hypot(h['vx'] - z['vx'], h['vy'] - z['vy']) < 1]
        if H: h = max(H, key=lambda h: h['z']); print('blind hit', {k: round(h[k], 3) for k in ('x', 'y', 'vx', 'vy', 'delta', 'z')}); return h
    T = F.tile(int(x) // 256 * 256, int(y) // 256 * 256); d = z['delta_au']; v = np.array([z['vx'], z['vy']]); c = np.zeros(2); g = lambda c: geom.linear(F.t, T.path(d, c[0], c[1]), F.tref); s = 1e-4
    for _ in range(3): J = np.array([(g(c + s * e) - g(c)) / s for e in np.eye(2)]).T; c = c + np.linalg.solve(J, v - g(c))
    print('no blind hit used, start from the JPL track', x, y, d); return dict(x=x, y=y, delta=d, va=c[0], vb=c[1])


if __name__ == '__main__':
    L.omp_set_num_threads(1); F = Field(sys.argv[1], 'fast'); m = F.meta; z = next(o for o in known.load_known(m['sector'], m['cam'], m['ccd']) if o['desig'] == sys.argv[2])
    S = orbit.posterior(F, start(F, z), steps=1500); print(json.dumps(S['summary'])); print('JPL r, delta', z['r_au'], z['delta_au'])
    T = orbit.targeted(m['sector'], m['cam'], m['ccd'], S, F=F, ncontrol=100); T.pop('track', 0); print('targeted, same sector (checks the code only)', json.dumps(T))
    orbit.horizons_check(S, sys.argv[2], [int(s) for s in sys.argv[3:]] or [m['sector'] + 1, m['sector'] + 13, m['sector'] + 26, m['sector'] + 39])
