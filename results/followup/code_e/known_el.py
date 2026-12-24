"""Nearest known distant orbits to a fitted one, by osculating elements near July 2019 (MPCORB of 23 Dec 2026, JPL comets) and by worker D's supplement. known_el.py a e i node peri"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects'); from search import orbit
def near(a, e, i, node, peri, top=6):
    z = np.load('/root/work/kd/objects.npz'); k = int(np.argmin(abs(z['tj'] - 2458668))); S = np.load('/root/work/kd/states.npy', mmap_mode='r'); j = np.flatnonzero(z['a'] > 5); Y = np.array(S[k][j], float); el = orbit.elements(Y[:, :3], Y[:, 3:]); w = lambda d: (d + 180) % 360 - 180
    s = lambda A, E, I, N, W: np.sqrt((np.log(np.abs(A) / a) / .05)**2 + ((E - e) / .05)**2 + ((I - i) / 1.)**2 + (w(N - node) * np.sin(np.radians(i)) / 1)**2 + (w(N + W - node - peri) / 15)**2)
    d = s(el['a'], el['e'], el['i'], el['node'], el['peri']); n, a_, U, arc = (z[c] for c in ('name', 'a', 'U', 'arc')); print('scaled distance (a 5%, e 0.05, i 1 deg, node 1 deg on the sky, longitude of perihelion 15 deg)')
    for o in d.argsort()[:top]: print('  %.1f' % d[o], n[j[o]], 'a %.1f e %.2f i %.1f node %.1f peri %.1f' % tuple(el[c][o] for c in ('a', 'e', 'i', 'node', 'peri')), 'U', U[j[o]], arc[j[o]])
    try:
        R = json.load(open('/root/work/kd/supp.json')); g = lambda c: np.array([float(r.get(c) or np.nan) for r in R]); d = s(g('a'), g('e'), g('i'), g('node'), g('peri')); d = np.where(np.isfinite(d), d, 1e9)
        for o in d.argsort()[:4]: print('  supp %.1f' % d[o], R[o])
    except FileNotFoundError: print('  supplement file missing: not checked')
if __name__ == '__main__': near(*map(float, sys.argv[1:6]))
