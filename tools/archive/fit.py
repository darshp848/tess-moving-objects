"""Orbit fit to positions: n-body, light time, observatory places. obs: list of dict(jd (UTC middle), ra, dec, se, sn (arcsec), site, tag)."""
import numpy as np, eph
SC = np.array([1e-3] * 3 + [1e-6] * 3)
def predict(S, t0, obs):
    jd = np.array([o['jd'] for o in obs]); f = eph.integrate(S, t0, jd.min(), jd.max()); S = np.atleast_2d(S); ra, de = np.empty((len(S), len(jd))), np.empty((len(S), len(jd)))
    for s in {o.get('site', 'geo') for o in obs}:
        k = [i for i, o in enumerate(obs) if o.get('site', 'geo') == s]; ra[:, k], de[:, k] = eph.sky(f, jd[k], s)
    return ra, de
def resid(S, t0, obs):
    ra, de = predict(S, t0, obs); R, D = np.array([o['ra'] for o in obs]), np.array([o['dec'] for o in obs])
    return np.concatenate([((R - ra + 180) % 360 - 180) * np.cos(np.radians(D)) * 3600, (D - de) * 3600], 1)      # observed minus computed, arcsec
def fit(S, t0, obs, prior=None, it=6):
    """prior: (state, inverse covariance). Returns state, covariance, chi2, residuals (E, N)."""
    S = np.array(S, float); w = 1 / np.concatenate([[o['se'] for o in obs], [o['sn'] for o in obs]]); h = np.array([2e-5] * 3 + [2e-8] * 3)
    for _ in range(it):
        P = np.vstack([S, S + np.diag(h), S - np.diag(h)]); r = resid(P, t0, obs); J = -(r[1:7] - r[7:13]).T / 2 / h * SC; A = J * w[:, None]; H = A.T @ A; g = A.T @ (r[0] * w)
        if prior is not None: Q = prior[1] * np.outer(SC, SC); H = H + Q; g = g + Q @ ((prior[0] - S) / SC)
        d = np.linalg.solve(H, g); S = S + d * SC
        if np.abs(d).max() < 1e-7: break
    C = np.linalg.inv(H) * np.outer(SC, SC); r = resid(S, t0, obs)[0]; n = len(obs); return S, C, float(((r * w) ** 2).sum()), np.c_[r[:n], r[n:]]
def draw(S, C, n=300, seed=1):
    s = SC; Q = C / np.outer(s, s); v, U = np.linalg.eigh(Q); return np.vstack([S, S + (np.random.default_rng(seed).normal(size=(n - 1, 6)) * np.sqrt(np.clip(v, 0, None))) @ U.T * s])
