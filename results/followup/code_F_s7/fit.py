"""Session F: one bound orbit through a TESS track and ground positions. Least squares on the barycentric state at the
TESS epoch, N-body (Sun and 8 planets, DE440) by search/orbit.Orbits, light time included, numerical derivatives.
Observations: dict(jd=JD TDB, obs=barycentric observer position au (3,), ra, dec deg, sig arcsec, tag)."""
import numpy as np
import cloud as c, t8, predict3 as p3
from search import orbit, known
AS = 206264.806


def tess_obs(T, sig=12.):
    ra, de = known.unit2sky(T.u.T); return [dict(jd=2457000 + t, obs=T.O(t), ra=float(a), dec=float(d), sig=sig, tag='TESS') for t, a, d in zip(T.t, ra, de)]


def ground_obs(mjd_utc, ra, dec, sig=0.25, tag='DECam'):
    ob, jd = p3.site(mjd_utc); return dict(jd=float(jd), obs=np.asarray(ob), ra=ra, dec=dec, sig=sig, tag=tag)


class Fit:
    def __init__(self, obs, jd0):
        self.obs = obs; self.jd0 = jd0; self.lo = min(o['jd'] for o in obs + [dict(jd=jd0)]) - 12; self.hi = max(o['jd'] for o in obs + [dict(jd=jd0)]) + 12

    def places(self, X, extra=None, h=4.):
        """RA, Dec (n, K) of states X (n, 6) at jd0 for the observations (or for extra = list of obs dicts)."""
        ob = extra if extra is not None else self.obs; lo = min(self.lo, min(o['jd'] for o in ob) - 12); hi = max(self.hi, max(o['jd'] for o in ob) + 12)
        O = orbit.Orbits(X, np.full(len(X), self.jd0), lo, hi, h=h); out = np.empty((len(X), len(ob), 2))
        for k, o in enumerate(ob): out[:, k] = np.array(known.unit2sky(O.seen(o['jd'], o['obs'])[0])).T
        return out

    def resid(self, X):
        p = self.places(X); ra = np.array([o['ra'] for o in self.obs]); de = np.array([o['dec'] for o in self.obs]); s = np.array([o['sig'] for o in self.obs])
        return np.concatenate([((p[:, :, 0] - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / s, (p[:, :, 1] - de) * 3600 / s], 1)

    def solve(self, x0, it=12, step=(1e-6, 1e-6, 1e-6, 1e-9, 1e-9, 1e-9)):
        x = np.array(x0, float); st = np.array(step); lam = 1e-3; r0 = self.resid(x[None])[0]; c0 = r0 @ r0
        for _ in range(it):
            Xp = np.r_[x[None], x + np.diag(st), x - np.diag(st)]; R = self.resid(Xp); J = ((R[1:7] - R[7:13]) / (2 * st[:, None])).T; A = J.T @ J; g = J.T @ R[0]
            for _k in range(8):
                dx = -np.linalg.solve(A + lam * np.diag(np.diag(A)), g); r1 = self.resid((x + dx)[None])[0]; c1 = r1 @ r1
                if c1 < c0: x, c0, lam = x + dx, c1, lam / 5; break
                lam *= 10
            else: break
        Xp = np.r_[x[None], x + np.diag(st), x - np.diag(st)]; R = self.resid(Xp); J = ((R[1:7] - R[7:13]) / (2 * st[:, None])).T; self.cov = np.linalg.pinv(J.T @ J); self.x = x; self.chi2 = float(R[0] @ R[0]); self.res = R[0]
        return x

    def elements(self, X=None):
        X = np.atleast_2d(self.x if X is None else X); s, sv = known.sun_state(self.jd0); return orbit.elements(X[:, :3] - s[0], X[:, 3:] - sv[0])

    def draw(self, n=2000, seed=0):
        return np.random.default_rng(seed).multivariate_normal(self.x, self.cov, n)

    def report(self, n=2000):
        from scipy.stats import chi2 as ch
        e = self.elements(); D = self.elements(self.draw(n)); dof = len(self.res) - 6; nt = sum(o['tag'] == 'TESS' for o in self.obs); K = len(self.obs)
        out = dict(epoch_jd_tdb=self.jd0, barycentric_icrf_state=self.x.tolist(), chi2=round(self.chi2, 2), dof=dof, p=float(ch.sf(self.chi2, dof)), elements={k: [float(v[0]), float(np.std(D[k]))] for k, v in e.items()},
                   resid_arcsec=[dict(tag=o['tag'], jd=o['jd'], dE=round(float(self.res[k] * o['sig']), 3), dN=round(float(self.res[K + k] * o['sig']), 3)) for k, o in enumerate(self.obs)])
        g = [k for k, o in enumerate(self.obs) if o['tag'] != 'TESS']; out['chi2_ground'] = round(float((self.res[g]**2).sum() + (self.res[[K + k for k in g]]**2).sum()), 2); out['n_ground'] = len(g); return out
