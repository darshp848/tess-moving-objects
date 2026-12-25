"""Orbit cloud of one TESS peak from its nine sky points. After survey-e code_e/cloud.py (same model and prior).
Each point gets 12 arcsec of independent error (4 arcsec in place, 0.46 arcsec/day in speed). Below z 9: 15 arcsec.
All bound orbits, forward and backward; velocity uniform inside the escape sphere, distance flat in ln from 2 to 200 au.
  C = Cloud('C2'); C.places(mjd_utc, site) -> ra, dec arrays (deg) seen from the ground (site = lat, lon, height m; None = Earth centre)"""
import os, sys, json, functools, numpy as np
from search import orbit, known
GM, CC = orbit.GM, orbit.C
WORK = os.environ.get('OPEN_WORK', 'work')
SITES = dict(decam=(-30.16606, -70.81489, 2215.), ps1=(20.7072, -156.2558, 3055.), ztf=(33.3563, -116.8650, 1712.), g96=(32.4429, -110.7893, 2789.), cfht=(19.8252, -155.4688, 4204.),
             mosaic=(31.9634, -111.5987, 2120.), bok=(31.9629, -111.6004, 2071.), i52=(32.4429, -110.7893, 2789.))
def tdb(m): return m + 2400000.5 + 69.184 / 86400
def site_xyz(site, mjd):
    """Barycentric place of the observer (au)."""
    if isinstance(site, np.ndarray): return site                       # TESS or any other place given directly
    j = tdb(mjd); e = known.eph()[0, 3].compute(j) / known.AU + known.eph()[3, 399].compute(j) / known.AU
    if site is None: return np.asarray(e)
    la, lo, h = SITES[site] if isinstance(site, str) else site; a, f = 6378.137, 1 / 298.257223563; la = np.radians(la); N = a / np.sqrt(1 - f * (2 - f) * np.sin(la)**2); rx, rz = (N + h / 1000) * np.cos(la), (N * (1 - f)**2 + h / 1000) * np.sin(la)
    T = np.radians((280.46061837 + 360.98564736629 * (mjd - 51544.5)) % 360 + lo); d = np.array([rx * np.cos(T), rx * np.sin(T), rz])
    from astropy.coordinates import FK5, ICRS, SkyCoord; import astropy.units as u; from astropy.time import Time     # precession of date to J2000 (enough: 0.01 arcsec here)
    c = SkyCoord(x=d[0], y=d[1], z=d[2], representation_type='cartesian', frame=FK5(equinox=Time(mjd, format='mjd'))).transform_to(FK5(equinox='J2000')).cartesian; return np.asarray(e) + np.array([c.x.value, c.y.value, c.z.value]) / known.AU
class M(orbit.Model):
    def __init__(self, sector, tr):
        O = known.tess(sector); t = np.array(tr['btjd']); u = np.array([np.ravel(known.sky2unit(a, b)) for a, b in zip(tr['ra'], tr['dec'])])
        self.n = u[4] / np.linalg.norm(u[4]); e = np.cross([0, 0, 1.], self.n); self.e = e / np.linalg.norm(e); self.q = np.cross(self.n, self.e)
        s = lambda t: known.sun_state(np.atleast_1d(t) + 2457000); ts = t - O(t) @ self.n / CC; self.t0 = float(ts[4]); self.dt = ts - self.t0
        self.R = O(ts) - s(ts)[0]; self.R0 = O(self.t0) - s(self.t0)[0][0]; self.V0 = O(self.t0, 1) - s(self.t0)[1][0]; self.Y = self.pl(u[None])[0]
    def pl(self, D): return np.stack([D @ self.e, D @ self.q], -1) / (D @ self.n)[..., None]
@functools.lru_cache(None)
def tracks(): return {o['no']: o for o in json.load(open(WORK + '/tracks.json'))}
class Cloud:
    def __init__(s, no, n=3000, sig=None, seed=0, span=130, track=None, sector=None):
        o = track or tracks()[no]; s.o = o; s.no = no; sig = sig or (12. if o['z'] >= 9 else 15.); s.sig = sig; m = s.m = M(sector or o['sector'], o['track']); rng = np.random.default_rng(seed); g_ = sig / 206264.806
        ld = rng.uniform(np.log(2), np.log(200), 90000); d = np.exp(ld); ve = np.sqrt(2 * GM / np.linalg.norm(m.R0 + d[:, None] * m.n, axis=1)); p = np.zeros((len(d), 6)); p[:, 4] = ld; p[:, 5] = (rng.uniform(-1, 1, len(d)) * ve * 1.02 - m.V0 @ m.n) / d   # repaired 00:58 UTC: the observer moves along the line of sight too
        B = np.c_[np.ones(9), m.dt]; A = np.linalg.pinv(B)
        for _ in range(4): k = np.einsum('ij,njk->nik', A, m.Y - m.pl(m.sky(p))); p[:, :2] += k[:, 0]; p[:, 2:4] += k[:, 1]
        chi = (((m.Y - m.pl(m.sky(p))) / g_)**2).sum((1, 2)); L = np.linalg.cholesky(np.linalg.inv(B.T @ B)) * g_; z = rng.normal(size=(len(d), 2, 2)); g = np.einsum('ij,njk->nik', L, z); p[:, :2] += g[:, 0]; p[:, 2:4] += g[:, 1]
        X, W = m.state(p); r = np.linalg.norm(X, axis=1); ok = (W * W).sum(1) < 2 * GM / r; w = np.exp(-(chi - chi[ok].min()) / 2) * ok * d**2 / ve**2; w /= w.sum(); k = rng.choice(len(d), n, p=w)
        s.neff = float(1 / (w**2).sum()); s.chi = float(chi[ok].min()); s.p = p[k]; s.fr = {a: getattr(m, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}; s.S = orbit.pack(s.fr, s.p, np.zeros(n)); s.S['Rsun'] = float(np.linalg.norm(m.R0)); s.el = s.S['el']; s.mjd0 = m.t0 + 56999.5; s.span = 0; s.reach(span)
    def reach(s, span):
        if span > s.span: s.span = span; s.O = orbit.Orbits(s.S['bary'], s.S['jd'], tdb(s.mjd0 - span) - 3, tdb(s.mjd0 + span) + 3)
    def places(s, mjd, site=None):
        s.reach(abs(mjd - s.mjd0) + 5); return known.unit2sky(s.O.seen(tdb(mjd), site_xyz(site, mjd))[0])
    def pc(s, k): return [round(float(v), 2) for v in np.percentile(s.el[k] if k in s.el else s.S['delta'], [2.5, 50, 97.5])]
if __name__ == '__main__':
    from multiprocessing import Pool
    def f(no):
        C = Cloud(no); t = [no, C.o['name'], 'neff %.0f chi %.1f' % (C.neff, C.chi), 'r', C.pc('r'), 'a', C.pc('a'), 'i', C.pc('i')]
        for d in (-60, -30, 0, 30, 60):
            ra, de = C.places(C.mjd0 + d); c = np.cos(np.radians(np.median(de))); x = np.c_[(ra - np.median(ra) + 180) % 360 - 180, de - np.median(de)] * [c, 1] * 3600; e = np.sqrt(np.linalg.eigvalsh(np.cov(x.T))); t.append('%+d: %.0fx%.0f"' % (d, e[1], e[0]))
        return ' '.join(map(str, t))
    for no in tracks(): known.tess(tracks()[no]['sector'])
    known.eph()
    with Pool(4) as p: [print(x, flush=True) for x in p.imap(f, list(tracks()))]
