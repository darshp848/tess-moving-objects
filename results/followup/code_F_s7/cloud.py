"""Session F copy of worker E code_e/cloud.py with the peaks of S7 1-4 (paths changed, model unchanged).
Orbit cloud of a TESS peak from its sky track alone (no cube).
The 9 path points (saved by tool D's check) get 12" of independent error each. That is 4" in mean position and
0.46"/day in rate, the errors measured for z 7.5 to 12 by tools/c. All bound orbits; uniform velocity
inside the escape sphere, flat in ln(distance) from 2 to 200 au. Model and prior as in search/orbit.py."""
import os, sys, json, numpy as np
os.environ.setdefault('TESS_KNOWN_CACHE', '/home/user/w7/cache'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
sys.path.insert(0, '/home/user/wt-s7')
from search import orbit, known
GM, C = orbit.GM, orbit.C
R = '/home/user/w7/'
PEAKS = {'p1': ('slow', 335.8, 7), 'p2': ('slow', 783.8, 7), 'ck46': ('slow', 1189.8, 7)}   # S7 cam 1 CCD 4 slow; tracks from origin/survey-e:results/part-c/s0007_1_4_slow_known.json
SIG = 12.


def track(name, x, key='fwd'):
    h = min(json.load(open(R + name + '_known.json'))[key], key=lambda h: abs(h['x'] - x)); return h['track'], h


class M(orbit.Model):
    def __init__(self, sector, tr):
        O = known.tess(sector); t = np.array(tr['btjd']); u = np.array([known.sky2unit(a, b) for a, b in zip(tr['ra'], tr['dec'])]).reshape(-1, 3)
        self.n = u[4] / np.linalg.norm(u[4]); e = np.cross([0, 0, 1.], self.n); self.e = e / np.linalg.norm(e); self.q = np.cross(self.n, self.e)
        s = lambda t: known.sun_state(np.atleast_1d(t) + 2457000); ts = t - O(t) @ self.n / C; self.t0 = float(ts[4]); self.dt = ts - self.t0
        self.R = O(ts) - s(ts)[0]; self.R0 = O(self.t0) - s(self.t0)[0][0]; self.V0 = O(self.t0, 1) - s(self.t0)[1][0]; self.Y = self.pl(u[None])[0]

    def pl(self, D): return np.stack([D @ self.e, D @ self.q], -1) / (D @ self.n)[..., None]


def cloud(sector, tr, n=3000, sig=SIG, seed=0, V=None):
    """S dict for orbit.predict / orbit.Orbits."""
    rng = np.random.default_rng(seed); m = M(sector, tr); s = sig / 206264.806
    ld = rng.uniform(np.log(2), np.log(200), 60000); d = np.exp(ld); ve = np.sqrt(2 * GM / np.linalg.norm(m.R0 + d[:, None] * m.n, axis=1))
    p = np.zeros((len(d), 6)); p[:, 4] = ld; p[:, 5] = rng.uniform(-1, 1, len(d)) * ve * 1.02 / d
    B = np.c_[np.ones(9), m.dt]; A = np.linalg.pinv(B)
    for _ in range(4): k = np.einsum('ij,njk->nik', A, m.Y - m.pl(m.sky(p))); p[:, :2] += k[:, 0]; p[:, 2:4] += k[:, 1]
    chi = (((m.Y - m.pl(m.sky(p))) / s)**2).sum((1, 2)); L = np.linalg.cholesky(np.linalg.inv(B.T @ B)) * s
    z = rng.normal(size=(len(d), 2, 2)); g = np.einsum('ij,njk->nik', L, z); p[:, :2] += g[:, 0]; p[:, 2:4] += g[:, 1]
    # proposal: ln d flat, gd = vr/d uniform in +-1.02 ve/d; target d^3/ve^3 dadb dgd -> weight d^3/ve^3 * ve/d
    X, W = m.state(p); r = np.linalg.norm(X, axis=1); ok = (W * W).sum(1) < 2 * GM / r
    w = np.exp(-(chi - chi[ok].min()) / 2) * ok * d**2 / ve**2; w /= w.sum(); k = rng.choice(len(d), n, p=w)
    fr = {a: getattr(m, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}; S = orbit.pack(fr, p[k], np.zeros(n))
    S.update(frame=fr, sector=sector, t0=m.t0, V=V, Rsun=float(np.linalg.norm(m.R0)), chi_min=float(chi[ok].min()), neff=float(1 / (w**2).sum()))
    return S


def pc(v): return [round(float(x), 3) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]


def load(k, **kw):
    n, x, s = PEAKS[k]; t, h = track(n, x); return cloud(s, t, **kw), h


def places(S, jds, site=None):
    """Astrometric RA, Dec (n) at each JD(TDB). site: function jd -> barycentric position (au); default Earth's centre."""
    O = orbit.Orbits(S['bary'], S['jd'], min(min(jds), S['jd'].min()) - 3, max(max(jds), S['jd'].max()) + 3)
    f = site or (lambda j: known.eph()[0, 3].compute(j) / known.AU + known.eph()[3, 399].compute(j) / known.AU)
    return [known.unit2sky(O.seen(j, np.asarray(f(j)))[0]) for j in jds]


if __name__ == '__main__':
    for k in PEAKS:
        S, h = load(k); e = S['el']; print(k, h['id'], 'chi2min %.2f neff %.0f t0 %.3f' % (S['chi_min'], S['neff'], S['t0']))
        for c in ('r', 'a', 'e', 'i', 'q'): print('  ', c, pc(e[c]))
        jd = [2457000 + S['t0'] + d for d in (-40, -20, -13, 0, 13, 20, 40)]
        for j, (ra, de) in zip(jd, places(S, jd)):
            c = np.cos(np.radians(np.median(de))); print('   %+5.0f d  RA %.4f Dec %.4f  sd E %.1f N %.1f arcsec' % (j - 2457000 - S['t0'], np.median(ra), np.median(de), 3600 * c * ra.std(), 3600 * de.std()))
