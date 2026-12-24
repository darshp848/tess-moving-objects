"""Plant the same objects in three sectors before star cleaning.
python -m three.plant orbits N SEED      write results/three/planted.json (random bound forward orbits, on all three chips at mid-sector)
python -m three.plant inject SEC         write data/.../cube_inj.npy
"""
import sys, json, shutil, numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
from search import geom, known, orbit, prf
from search.load import get_wcs
from search.inject import VT, ZP
C = known.CLIGHT; FIELDS = [(19, 1, 4), (59, 1, 4), (73, 1, 3)]; P0 = Path('results/three/planted.json'); MAGS = (21.5, 23.0); EXTRA = (20.25, 21.5)
name = lambda f: 'data/s%04d_%d_%d' % f


class Chip:
    def __init__(s, f, t=None):
        s.f = f; d = Path(name(f)) / 'meta.json'
        if d.exists(): m = json.load(open(d)); s.w = get_wcs(m); s.t = np.array([b['btjd'] for b in m['bins']]); s.meta = m
        else: h = known.field(*f); s.w = known.wcs_of(h); s.t = np.linspace(h['t0'] + .02, h['t1'] - .02, 600)
        s.O = known.tess(f[0]); a, b = np.deg2rad(s.w.all_pix2world([[1023.5, 1023.5]], 0)[0]); s.u = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); s.tref = (s.t[0] + s.t[-1]) / 2

    def nodes(s, orb, tn):
        """Pixel positions (n, len(tn), 2) at barycentric cube times tn."""
        ts = tn - s.O(tn) @ s.u / C; ob = s.O(ts); U = np.stack([orb.seen(t + 2457000, o)[0] for t, o in zip(ts, ob)], 1)      # 3, T, n
        x, y = known.sky2pix(s.w, *known.unit2sky(U.reshape(3, -1))); return np.stack([x, y], -1).reshape(len(tn), -1, 2).transpose(1, 0, 2)


def span(chips): return min(c.t[0] for c in chips) + 2456990., max(c.t[-1] for c in chips) + 2457010.


def orbits(n=400, seed=11):
    r = np.random.default_rng(seed); chips = [Chip(f) for f in FIELDS]; A = chips[0]; out = []; tried = 0; ons = np.zeros(3); obs = geom.observer(A.t)
    while len(out) < n:
        S = []
        for _ in range(3000):
            x, y = r.uniform(5, 2042, 2); a, b = np.deg2rad(A.w.all_pix2world([[x, y]], 0)[0]); nn = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); e = np.array([-np.sin(a), np.cos(a), 0]); q = np.cross(nn, e)
            pole = np.array([0, -np.sin(known.EPS), np.cos(known.EPS)]); east = np.cross(pole, nn)
            dl = np.exp(r.uniform(*np.log(geom.RANGES['slow']['delta']))); ts = A.tref - A.O(A.tref) @ nn / C; jd = 2457000 + ts - dl / C; s, sv = [z[0] for z in known.sun_state(2457000 + ts)]; X = A.O(ts) - s + dl * nn; rh = np.linalg.norm(X); vm = np.sqrt(1.6 * geom.GM / rh)
            sp = vm * np.sqrt(r.uniform()); th = r.uniform(0, 2 * np.pi); vr = r.normal(0, .25 * vm); V = sp * (np.cos(th) * e + np.sin(th) * q) + vr * nn
            if V @ east <= 0 or V @ V >= 2 * geom.GM / rh * .98: continue
            S.append((np.r_[X + s, V + sv], jd, x, y, dl, rh))
        orb = orbit.Orbits(np.array([z[0] for z in S]), np.array([z[1] for z in S]), *span(chips), h=8.); on = np.ones(len(S), bool)
        N = [c.nodes(orb, np.linspace(c.t[0], c.t[-1], 9)) for c in chips]; v0 = geom.linear(np.linspace(A.t[0], A.t[-1], 9), N[0], A.tref); sp = np.hypot(*v0.T); on &= (sp >= 1) & (sp <= 6); tried += on.sum(); base = on.copy()
        for k, q in enumerate(N): m = q[:, 4]; g = np.isfinite(m).all(1) & (m > 5).all(1) & (m < 2042).all(1); ons[k] += (g & base).sum(); on &= g
        for k in np.where(on)[0]:
            if len(out) == n: break
            el = orbit.elements(*[z[None] for z in (lambda st, jd: (st[:3] - known.sun_state(jd)[0][0], st[3:] - known.sun_state(jd)[1][0]))(S[k][0], S[k][1])])
            dd = []
            for c in chips: o = orb.seen(c.tref + 2457000, c.O(c.tref)); dd.append([float(o[1][k]), float(o[2][k])])
            V = float(r.uniform(*(MAGS if len(out) < n // 2 else EXTRA))); Vs = [V + 5 * np.log10(a * b / dd[0][0] / dd[0][1]) for a, b in dd]
            out.append(dict(state=S[k][0].tolist(), jd=float(S[k][1]), V=V, Vs=[float(v) for v in Vs], delta=S[k][4], r=S[k][5], a=float(el['a'][0]), e=float(el['e'][0]), i=float(el['i'][0]), pos=[[float(v) for v in q[k, 4]] for q in N], vel=[[float(v) for v in geom.linear(np.linspace(c.t[0], c.t[-1], 9), q[k], c.tref)] for c, q in zip(chips, N)]))
        print(len(out), 'of', int(tried), 'on chip share', (ons / tried).round(3), flush=True)
    P0.parent.mkdir(exist_ok=True, parents=True); json.dump(dict(seed=seed, mags=[MAGS, EXTRA], tried=int(tried), share_on_chip=(ons / tried).tolist(), objects=out), open(P0, 'w'))


def inject(k, hours=1.):
    f = FIELDS[k]; d = Path(name(f)); c = Chip(f); L = json.load(open(P0))['objects']; st = np.array([o['state'] for o in L]); jd = np.array([o['jd'] for o in L]); chips = [Chip(g) for g in FIELDS]
    orb = orbit.Orbits(st, jd, *span(chips), h=8.); t = c.t; sub = (np.arange(3) - 1) / 3 * hours / 24; ts = (t[:, None] + sub).ravel(); tn = np.linspace(ts[0], ts[-1], 60); X = CubicSpline(tn, c.nodes(orb, tn), axis=1)(ts)
    src, dst = d / 'cube.npy', d / 'cube_inj.npy'; shutil.copyfile(src, dst); cube = np.lib.format.open_memmap(dst, mode='r+'); ib = [b['bin'] for b in c.meta['bins']]; add = {}; truth = []
    for o, Q in zip(L, X):
        fl = 10 ** (-.4 * (o['Vs'][k] - VT - ZP)); Q = Q.reshape(len(t), 3, 2); m = Q[len(t) // 2, 1]; A = prf.model(*f, *m); ct = np.rint(Q[:, 1]); K = sum(prf.stamp(A, Q[:, j, 0] - ct[:, 0], Q[:, j, 1] - ct[:, 1]) for j in range(3)) / 3; on = 0
        for i in range(len(t)):
            cx, cy = ct[i].astype(int)
            if 5 <= cx < 2043 and 5 <= cy < 2043: add.setdefault(ib[i], []).append((cx, cy, (fl * K[i]).astype('f4'))); on += 1
        v = geom.linear(t, Q[:, 1], c.tref); xr = np.array([np.interp(c.tref, t, Q[:, 1, j]) for j in (0, 1)]); truth.append(dict(x=float(xr[0]), y=float(xr[1]), vx=float(v[0]), vy=float(v[1]), V=o['Vs'][k], V19=o['V'], frac=on / len(t), rate=float(np.hypot(*v)), delta=o['delta']))
    for i, l in add.items():
        z = np.array(cube[i], 'f4')
        for cx, cy, q in l: z[cy - 5:cy + 6, cx - 5:cx + 6] += q
        cube[i] = z
    cube.flush(); json.dump(truth, open(f'results/three/truth_s{f[0]:04d}.json', 'w')); print('injected', len(L), 'into', d, flush=True)


if __name__ == '__main__': orbits(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == 'orbits' else inject([f[0] for f in FIELDS].index(int(sys.argv[2])))
