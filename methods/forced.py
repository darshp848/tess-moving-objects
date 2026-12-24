"""Forced stack in a third sector along the orbit fitted to two (or more) blind peaks.

    from methods import forced
    fit = forced.pair([track1, track2]); forced.run(F3, fit)
Tracks are straight lines per sector (methods/linktool). Orbits are drawn from the fit; every path is summed in the third
sector; the best sum counts. Null: the whole bundle moved to random places of the same CCD, and the same reversed in time."""
import search, json, os, sys, numpy as np
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'linktool'))
from search import geom, known, stack, clean
from search.load import get_wcs
import link, ephem


class Small:
    """WCS and times of a field without its cubes. t: cleaned bin times (BTJD, barycentric)."""
    def __init__(self, s, c, k, t): self.w = known.wcs_of(known.field(s, c, k)); self.t = np.asarray(t); self.meta = dict(sector=s, cam=c, ccd=k); self.obs = geom.observer(self.t); self.tref = float((self.t[0] + self.t[-1]) / 2)


def track(F, h, sigma=(4., .6)):
    """One saved peak -> a straight line on the sky. Uses the tile frame of the hit."""
    T = geom.Tile(F.w, h['tx'] + 128, h['ty'] + 128, F.t, F.obs, F.tref); q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; s = F.w.all_pix2world(q, 0)
    tb = F.t + 2457000.; ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C; m = len(ts) // 2; f = link.frame_at(*s[m]); y = link.plane(link.unit(s[:, 0], s[:, 1]), f); g = np.linspace(ts[0], ts[-1], link.NLINE)
    yg = np.stack([np.interp(g, ts, y[:, a]) for a in (0, 1)], 1); k = np.polyfit(g - g.mean(), yg, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w)
    return dict(id=f"{F.meta['sector']}-{h['x']:.0f}-{h['y']:.0f}", sector=F.meta['sector'], line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))), rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sigma[0], sigma_rate=sigma[1]))


def pair(tr, n=200, seed=0):
    """Fit and n orbits drawn from it (importance check: only draws within chi2 + 20 of the best are kept)."""
    f = link.fit(tr); D = link.Data(sorted(tr, key=lambda q: q['line']['start'])); p, c, cov = link.lm(D, np.array(f['par'])); r = np.random.default_rng(seed); out = [p]; L = np.linalg.cholesky(cov + np.diag(np.diag(cov)) * 1e-9)
    for _ in range(n * 6):
        q = p + L @ r.normal(size=6)
        if q[4] <= 0: continue
        e = D.res(q); e = e @ e
        if e < c + 20: out.append(q)
        if len(out) > n: break
    return dict(fit=f, D=D, orbits=np.array(out), verdict=link.verdict(f))


def paths(F, P):
    """Pixel paths (n, T, 2) of the drawn orbits in field F."""
    D = P['D']; ra, de = F.w.all_pix2world(1023.5, 1023.5, 0); n = link.unit(ra, de); tb = F.t + 2457000.; ts = tb - ephem.tess(tb) @ n / link.C; k = np.unique(np.r_[np.arange(0, len(ts), 8), len(ts) - 1]); ob = ephem.tess(ts[k]); Q = []
    for p in P['orbits']:
        u = link.model(p, D.F, D.o0, D.t0, ts[k], ob, link.PT[0], link.PP, link.MASS); x, y = known.sky2pix(F.w, np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2])))
        from scipy.interpolate import CubicSpline
        Q.append(np.stack([CubicSpline(ts[k], a)(ts) for a in (x, y)], 1))
    return np.array(Q)


def zval(F, Q, u): a, w, z = stack.score(F, Q[..., 0], Q[..., 1]); return np.where(w.sum(1) > .15 * len(F.t), (z - u[0]) / u[1], -9.), w.sum(1)


def unit(F, Q, n=3000, seed=3):
    """Local noise unit: paths like these at random places of the CCD."""
    r = np.random.default_rng(seed); c = Q[r.integers(len(Q), size=n)]; c = c - c.mean(1, keepdims=True) + r.uniform(60, 1988, (n, 1, 2)); a, w, z = stack.score(F, c[..., 0], c[..., 1]); z = z[w.sum(1) > .3 * len(F.t)]; m = np.median(z); return m, 1.4826 * np.median(abs(z - m))


def run(F, P, null=2000, seed=1, truth=None):
    Q = paths(F, P); on = ((Q > 0) & (Q < 2047)).all(2).mean(); u = unit(F, Q); z, w = zval(F, Q, u); k = z.argmax(); r = np.random.default_rng(seed); mid = Q[:, len(F.t) // 2]; N = []
    for s in (1, -1):
        for _ in range(null // 2):
            c = r.uniform(80, 1968, 2); B = (Q[:, ::s] - Q[0].mean(0)) + c; B = B[r.permutation(len(B))[:200]]; q = zval(F, B, u); 
            if (q[1] > .3 * len(F.t)).any(): N.append(q[0].max())
    N = np.array(N); o = dict(on_chip=round(float(on), 2), spread_px=np.round(np.percentile(mid, 97.5, 0) - np.percentile(mid, 2.5, 0), 1).tolist(), z=round(float(z[k]), 2), x=round(float(mid[k, 0]), 1), y=round(float(mid[k, 1]), 1), p=float((1 + (N >= z[k]).sum()) / (1 + len(N))), null_n=len(N), null_over4=float((N >= 4).mean()), null_95=round(float(np.percentile(N, 95)), 2))
    if truth is not None: zt, _ = zval(F, truth[None], u); d = np.hypot(*(Q[k] - truth).T); o.update(z_catalogue=round(float(zt[0]), 2), miss_px=round(float(np.median(d)), 2))
    return o
