"""Own orbit tools for review R. Dynamics are JPL Horizons' (user-given osculating elements, full n-body there); the fit is mine.
State = barycentric ICRF position and velocity (au, au/day) at EPOCH (JD TDB)."""
import numpy as np, json, hz
from concurrent.futures import ThreadPoolExecutor
EPOCH = 2458395.5; K2 = 0.01720209895**2; EPS = np.radians(84381.448 / 3600)
ROT = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])   # ICRF equatorial -> ecliptic J2000
SUN = np.array(hz.vectors('10', '500@0', [EPOCH])[0])

def elements(state):
    h = state - SUN; r = ROT @ h[:3]; v = ROT @ h[3:]; R = np.linalg.norm(r); L = np.cross(r, v); n = np.cross([0, 0, 1], L)
    evec = np.cross(v, L) / K2 - r / R; e = np.linalg.norm(evec); a = 1 / (2 / R - v @ v / K2); inc = np.arccos(L[2] / np.linalg.norm(L))
    om = np.arctan2(n[1], n[0]) % (2 * np.pi); w = np.arccos(np.clip(n @ evec / np.linalg.norm(n) / e, -1, 1)); w = 2 * np.pi - w if evec[2] < 0 else w
    nu = np.arccos(np.clip(evec @ r / e / R, -1, 1)); nu = 2 * np.pi - nu if r @ v < 0 else nu
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = E - e * np.sin(E); M = (M + np.pi) % (2 * np.pi) - np.pi
    tp = EPOCH - M / np.sqrt(K2 / a**3)
    return dict(EPOCH=EPOCH, EC=e, QR=a * (1 - e), TP=tp, OM=np.degrees(om), W=np.degrees(w), IN=np.degrees(inc), a=a, M=np.degrees(M))

def predict(state, sets):
    """sets: list of (site, [jd_ut...]). Returns list of arrays (n,2) RA, Dec deg."""
    el = elements(np.asarray(state, float)); return [np.array([(r[1], r[2]) for r in hz.obs(el, site, jds)]) for site, jds in sets]

STEP = np.array([2e-4, 2e-4, 2e-4, 2e-7, 2e-7, 2e-7])
def jac(state, sets):
    """central prediction and derivative d(E,N arcsec)/d(state) by one-sided differences, Horizons calls 4 at a time."""
    states = [np.array(state, float)] + [np.array(state, float) + np.eye(6)[k] * STEP[k] for k in range(6)]
    with ThreadPoolExecutor(4) as ex: P = list(ex.map(lambda s: predict(s, sets), states))
    p0 = np.concatenate(P[0]); c = np.cos(np.radians(p0[:, 1])); J = []
    for k in range(6):
        d = np.concatenate(P[k + 1]) - p0; J.append(np.c_[d[:, 0] * c * 3600, d[:, 1] * 3600].ravel() / STEP[k])
    return p0, np.array(J).T      # p0 (n,2); J (2n,6), rows ordered E0,N0,E1,N1,...

def resid(p, obs):
    """observed minus predicted, E and N arcsec; obs array (n,2) deg"""
    c = np.cos(np.radians(obs[:, 1])); return np.c_[((obs[:, 0] - p[:, 0] + 180) % 360 - 180) * c * 3600, (obs[:, 1] - p[:, 1]) * 3600]

def fit(state, sets, obs, sig, iters=4, log=print):
    state = np.array(state, float); w = np.repeat(1 / np.asarray(sig, float), 2)
    for it in range(iters):
        p0, J = jac(state, sets); r = resid(p0, obs).ravel(); A = J * w[:, None]; b = r * w
        sc = np.linalg.norm(A, axis=0); dx, *_ = np.linalg.lstsq(A / sc, b, rcond=1e-12); dx /= sc; state = state + dx
        log('  iter %d chi2 before step %.2f, step (arcsec-equivalent) %.3g' % (it, b @ b, np.abs(J @ dx).max()))
    p0, J = jac(state, sets); r = resid(p0, obs); A = J * w[:, None]; sc = np.linalg.norm(A, axis=0)
    U, S, Vt = np.linalg.svd(A / sc, full_matrices=False); cov = (Vt.T / S**2) @ Vt / np.outer(sc, sc)
    return state, cov, r, float(((r.ravel() * w)**2).sum())
