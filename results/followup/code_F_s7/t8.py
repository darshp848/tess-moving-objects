"""Session F. Orbits with PUBLISHED a, e, i, r (Han et al. 2026, TNO-8) through the mid-sector place of a TESS track.
Given the sky place, r fixes the point in space, i fixes the orbit plane up to two choices (N+: moving north, N-),
a, e, r fix the speed and its radial part up to a sign (R+: receding from the Sun, R-). Convention A: r holds at mid
Sector 7. Convention B: r holds at mid Sector 88 (two-body step back to Sector 7).
T1: chi2 of the 9 track points (12 arcsec each) on each branch, free sky place. Rules: s0007_1_4_336_1813_rules_F.txt.
  python t8.py t1            -> t1.json
"""
import os, sys, json, pickle, numpy as np
import cloud as c
from search import orbit, known
GM, C, EPS = orbit.GM, orbit.C, known.EPS
TNO8 = dict(a=43.94, e=0.099, i=25.90, r=42.2)
BOX = dict(a=0.15, e=0.004, i=0.03, r=0.06)
SIG = 12.
ECL = np.array([0, -np.sin(EPS), np.cos(EPS)])            # ecliptic pole in ICRF
T88 = 2460704.5                                            # mid Sector 88 (known.mids), JD
W = '/home/user/w7/'


def r_at_s7(a, e, r88, sR, dt):
    """Distance at Sector 7 for a two-body orbit that has distance r88, dt days later; sR = sign of radial speed at Sector 7.
    Returns r7 (nan when impossible). Vector inputs."""
    n = np.sqrt(GM / a**3); out = np.full(a.shape, np.nan)
    for s88 in (1, -1):
        E88 = s88 * np.arccos(np.clip((1 - r88 / a) / e, -1, 1)); M7 = E88 - e * np.sin(E88) - n * dt
        x = M7 + e * np.sin(M7)
        for _ in range(30): x -= (x - e * np.sin(x) - M7) / (1 - e * np.cos(x))
        ok = np.sign(np.sin(x)) == sR; out = np.where(ok & ~np.isfinite(out), a * (1 - e * np.cos(x)), out)
    return out


class Track:
    def __init__(self, sector, tr, tess=None):
        self.O = tess or known.tess(sector); self.t = np.array(tr['btjd']); self.u = np.array([known.sky2unit(a, b) for a, b in zip(tr['ra'], tr['dec'])]).reshape(-1, 3)
        self.t0 = float(self.t[4]); n = self.u[4] / np.linalg.norm(self.u[4]); e = np.cross([0, 0, 1.], n); self.n, self.e = n, e / np.linalg.norm(e); self.q = np.cross(self.n, self.e)
        self.Y = self.pl(self.u.T); B = np.c_[np.ones(len(self.t)), self.t - self.t0]; self.lin = np.linalg.lstsq(B, self.Y, rcond=None)[0]
        self.chi_lin = float((((self.Y - B @ self.lin) * 206264.806 / SIG)**2).sum())

    def pl(self, D):
        """tangent-plane coordinates (rad) of directions D (3, ...) -> (..., 2)"""
        D = np.moveaxis(np.asarray(D), 0, -1); return np.stack([D @ self.e, D @ self.q], -1) / (D @ self.n)[..., None]

    def states(self, ab, a, e, inc, r, sN, sR):
        """Barycentric states (n, 6) at the emission time for sky offsets ab (n, 2) rad at t0 and elements (arrays)."""
        u = self.n + ab[:, :1] * self.e + ab[:, 1:] * self.q; u /= np.linalg.norm(u, axis=1)[:, None]; jd0 = 2457000 + self.t0; o = self.O(self.t0); d = np.full(len(u), r.mean())
        for _ in range(4):
            s = known.sun_state(jd0 - d / C)[0]; R = o - s; b = (u * R).sum(1); d = -b + np.sqrt(b * b - (R * R).sum(1) + r * r)
        s, sv = known.sun_state(jd0 - d / C); X = o + d[:, None] * u - s; xh = X / r[:, None]
        zp = ECL - (xh @ ECL)[:, None] * xh; cb = np.linalg.norm(zp, axis=1); zp /= cb[:, None]; w = np.cross(xh, ECL); w /= np.linalg.norm(w, axis=1)[:, None]
        A = np.cos(np.radians(inc)) / cb; ok = np.abs(A) <= 1; B = np.sqrt(np.clip(1 - A * A, 0, 1))
        V = []
        for sb in (1, -1):
            nrm = A[:, None] * zp + sb * B[:, None] * w; th = np.cross(nrm, xh); V.append(th)
        north = (V[0] @ ECL) > (V[1] @ ECL); th = np.where((north == (sN > 0))[:, None], V[0], V[1])
        h = np.sqrt(GM * a * (1 - e * e)); vt = h / r; vr2 = GM * (2 / r - 1 / a) - vt * vt; ok &= vr2 >= 0; vr = sR * np.sqrt(np.clip(vr2, 0, None))
        Vh = vr[:, None] * xh + vt[:, None] * th
        return np.c_[X + s, Vh + sv], jd0 - d / C, ok

    def sky(self, bary, jd):
        """tangent-plane track (n, T, 2) rad seen from TESS."""
        Ob = orbit.Orbits(bary, jd, 2457000 + self.t.min() - 4, 2457000 + self.t.max() + 4, h=1.)
        return np.stack([self.pl(Ob.seen(2457000 + t, self.O(t))[0]) for t in self.t], 1)

    def sample(self, el, sN, sR, conv, n=2000, seed=0, box=BOX, t88=T88):
        """n orbits of one branch inside the box, sky place fitted to the track then scattered by its error; chi2 each."""
        g = np.random.default_rng(seed); a, e, inc, r = [el[k] + box[k] * g.uniform(-1, 1, n) for k in 'aeir']
        if conv == 'B': r = r_at_s7(a, e, r, sR, t88 - 2457000 - self.t0)
        ok0 = np.isfinite(r); r = np.where(ok0, r, el['r']); ab = np.tile(self.lin[0], (n, 1))
        for k in range(3):
            S, jd, ok = self.states(ab, a, e, inc, r, sN, sR); Y = self.sky(S, jd); ab += (self.Y - Y).mean(1)
        ab += g.normal(size=(n, 2)) * SIG / 3 / 206264.806
        S, jd, ok = self.states(ab, a, e, inc, r, sN, sR); Y = self.sky(S, jd); chi = (((self.Y - Y) * 206264.806 / SIG)**2).sum((1, 2)); ok &= ok0
        return dict(bary=S, jd=jd, chi=np.where(ok, chi, np.inf), ok=ok, el=dict(a=a, e=e, i=inc, r7=r), ab=ab)


BR = [(sN, sR, cv) for cv in 'AB' for sN in (1, -1) for sR in (1, -1)]
name = lambda b: f"{b[2]} N{'+' if b[0] > 0 else '-'} R{'+' if b[1] > 0 else '-'}"


def t1(T, el=TNO8, n=300, box=BOX, t88=T88):
    out = {}
    for b in BR:
        s = T.sample(el, *b, n=n, box=box, t88=t88); k = int(np.argmin(s['chi'])); rate = None
        if np.isfinite(s['chi'][k]):
            Y = T.sky(s['bary'][k:k + 1], s['jd'][k:k + 1])[0]; rate = (np.linalg.lstsq(np.c_[np.ones(len(T.t)), T.t - T.t0], Y, rcond=None)[0][1] * 206264.806).round(3).tolist()
        out[name(b)] = dict(dchi2=None if rate is None else round(float(s['chi'][k] - T.chi_lin), 2), rate_arcsec_day_EN=rate, r7=round(float(s['el']['r7'][k]), 3), share_valid=round(float(s['ok'].mean()), 3))
    return out


if __name__ == '__main__':
    if sys.argv[1] == 't1':
        res = {}
        for k in c.PEAKS:
            nm, x, sec = c.PEAKS[k]; tr, h = c.track(nm, x); T = Track(sec, tr); res[k] = dict(id=h['id'], measured_rate_arcsec_day_EN=(T.lin[1] * 206264.806).round(3).tolist(), chi2_line=round(T.chi_lin, 3), branches=t1(T))
            print(k, json.dumps(res[k], indent=1), flush=True)
        json.dump(res, open(W + 't1.json', 'w'), indent=1)
