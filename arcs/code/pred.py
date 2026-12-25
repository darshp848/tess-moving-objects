"""Prediction from single-exposure positions (splits.py orbit model). fit(o) -> object, orbit; at(...) -> place, covariance."""
import os, sys, json, numpy as np; from pathlib import Path
R = Path(__file__).resolve().parents[1]; os.environ.setdefault('SPLITS_CACHE', '/tmp/w/eph'); sys.path.insert(0, str(R / 'code')); import splits as S
S.STN.update({'500': (0., 0., 0.), 'T14': S.STN['T14'], '809': (289.26626, .873440, -.486052), '309': (289.59569, .909943, -.414336), 'W91': (289.6081, .912, -.4098), '675': (243.140, .836325, .546877), 'T08': (204.523980, .941705, .337237), 'X05': (289.25058, .864981, -.500958), '703': (249.26736, .845315, .533213), 'Q64': (149.07085, .855610, -.516261), '413': (149.0661, .855595, -.516262)})
from astropy.time import Time
def old(o): return [tuple(p[k] for k in ('utc_mid', 'stn', 'ra_deg', 'dec_deg', 'rms_ra', 'rms_dec')) for p in json.load(open(R / f'work/{o}_old.json'))['positions']]
def new(o):
    f = R / 'positions.json'
    return [tuple(p[k] for k in ('utc_mid', 'stn', 'ra_deg', 'dec_deg', 'rms_ra', 'rms_dec')) for p in json.load(open(f)).get(o, {}).get('positions', [])] if f.exists() else []
def obj(L): return S.Obj(*[list(c) for c in zip(*[(q[0].rstrip('Z'),) + tuple(q[1:]) for q in L])])
def fit(o, extra=False): s = obj(old(o) + (new(o) if extra else [])); return s, s.fit()
def at(s, f, utc, stn):
    """RA, Dec (deg), covariance (arcsec^2, east north), distance from telescope and Sun (au)"""
    p, c, cov = f; jd, ob = S.site(utc, stn); m = lambda q: S.model(q, s.F, s.o0, s.k0, jd, ob, S.PT, S.PP, S.MASS); u = m(p); n = np.linalg.norm(u, axis=1); ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360; de = np.degrees(np.arcsin(u[:, 2] / n)); Fi = np.array([S.frame(a, b) for a, b in zip(ra, de)])
    J = np.stack([np.einsum('ijk,ik->ij', Fi, (m(p + e) - m(p - e)) / n[:, None])[:, :2] / 2 / h * S.AS for h, e in zip(s.STEP, np.diag(s.STEP))], 2); return ra, de, np.einsum('nia,ab,njb->nij', J, cov, J)
def dist(s, f, utc):
    x, v = s.state(f[0]); jd = Time(utc).tdb.jd; q = S.propagate(x, v, s.k0, np.atleast_1d(jd - .15), S.PT, S.PP, S.MASS)[:, :3]; e = S.earth(np.atleast_1d(jd)); su = np.array([S.K[0, 10].compute(j) / S.AU for j in np.atleast_1d(jd)]); return np.linalg.norm(q - e, axis=1), np.linalg.norm(q - su, axis=1)
