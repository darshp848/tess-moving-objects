"""P4, second program, ground images. Own measuring code. From follow_img.py only the CATCH list and Gaia list. Rule: rule.md."""
import sys, json, io, gzip, time, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1]), str(HERE.parent / 'P1'), str(HERE.parents[2])]
import wide_check as wc, follow_img as fi
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from astropy.coordinates import get_body_barycentric as gb, EarthLocation, solar_system_ephemeris; import astropy.units as u
from scipy.integrate import solve_ivp; from scipy.signal import fftconvolve; from scipy.ndimage import spline_filter, map_coordinates; from scipy.optimize import least_squares
D = Path('/home/user/p1data'); fi.W = D; wc.D = D; GM = 0.01720209895**2; EPS = np.radians(84381.448 / 3600); C = 173.144632674
PL = dict(jupiter=1 / 1047.3486, saturn=1 / 3497.898, uranus=1 / 22902.98, neptune=1 / 19412.24); ROT = np.array([[1, 0, 0], [0, np.cos(EPS), -np.sin(EPS)], [0, np.sin(EPS), np.cos(EPS)]])
SITE = dict(G96=EarthLocation.from_geodetic(-110.7917 * u.deg, 32.4420 * u.deg, 2791 * u.m), DECAM=EarthLocation.from_geodetic(-70.8065 * u.deg, -30.1691 * u.deg, 2215 * u.m)); wrap = lambda a: (a + 180) % 360 - 180
bp = lambda b, jd: gb(b, Time(jd, format='jd', scale='tdb')).xyz.to_value('au').T
_tab = {}
T0 = 2460571.5; Y0 = np.array([41.82335135805386, -9.126318741450799, 10.935605469467578, 1.6134377721557162e-05, 0.0016458847931432388, 0.001884972042162647])      # handed over by the first program: barycentric, equatorial


def body(b):                                                # barycentric places of Sun and planets as splines
    from scipy.interpolate import CubicSpline
    if b not in _tab: t = np.arange(2459700., 2461100., 4.); _tab[b] = CubicSpline(t, bp(b, t))
    return _tab[b]


def acc(t, y):
    r = body('sun')(t) - y[:3]; a = GM * r / np.linalg.norm(r)**3
    for b, m in PL.items(): r = body(b)(t) - y[:3]; a = a + GM * m * r / np.linalg.norm(r)**3
    return np.r_[y[3:], a]


def bary(o):
    """Handed vector (heliocentric ecliptic J2000, au and au/day) to barycentric equatorial."""
    s = body('sun'); return np.r_[ROT @ o['x'] + s(o['jd']), ROT @ o['v'] + s(o['jd'], 1)]


def run(y0, t0, ts):
    """Barycentric places at TDB times ts, Sun and four giant planets."""
    ts = np.asarray(ts, float); out = np.zeros((len(ts), 3))
    for sgn in (1, -1):
        k = np.where((ts - t0) * sgn >= 0)[0]
        if len(k): e = t0 + sgn * (abs(ts[k] - t0).max() + 1); q = solve_ivp(acc, (t0, e), y0, rtol=1e-10, atol=1e-12, dense_output=True); out[k] = q.sol(ts[k])[:3].T
    return out


def observer(jd, site):
    t = Time(jd, format='jd', scale='utc'); return bp('earth', t.tdb.jd) + SITE[site].get_gcrs_posvel(t)[0].xyz.to_value('au').T, t.tdb.jd


def radec(y0, t0, O, tdb):
    lt = np.full(len(tdb), 44 / C)
    for _ in range(3): d = run(y0, t0, tdb - lt) - O; r = np.linalg.norm(d, axis=1); lt = r / C
    return np.stack([np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / r))], 1)


def sky(y0, t0, jd, site): O, tdb = observer(np.atleast_1d(jd), site); return radec(y0, t0, O, tdb)


# ---- DECam frames: whole CCD from the Legacy Surveys viewer, own cut, TPV plate solution kept
def frames(ra, de, layer='ls-dr11'): return [q['name'] for q in fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=ra - .002, rahi=ra + .002, declo=de - .002, dechi=de + .002, layer=layer)).json()['polys'] if q['name'].startswith('decam')]


def deframe(name, ra, de, half=260., layer='ls-dr11'):
    f = D / 'cut' / f"{name.replace(' ', '_')}_{ra:.3f}_{de:.3f}.npz"
    if not f.exists():
        z = fi.get(f"https://www.legacysurvey.org/viewer/image-data/{layer}/{name.replace(' ', '-')}", timeout=150).content; q = fits.open(io.BytesIO(gzip.decompress(z) if z[:2] == b'\x1f\x8b' else z)); h = q[-1].header; a = q[-1].data; w = WCS(h); k = int(half / .262); x, y = [int(round(float(v))) for v in w.all_world2pix(ra, de, 0)]
        x0, x1, y0, y1 = max(0, x - k), min(a.shape[1], x + k), max(0, y - k), min(a.shape[0], y + k); p = q[0].header; m = [float(e[s]) for e in (p, h) for s in ('MJD-OBS', 'MJD_OBS') if s in e]
        if not m and 'DATE-OBS' in p: m = [Time(p['DATE-OBS']).mjd]
        h['CRPIX1'] -= x0; h['CRPIX2'] -= y0; np.savez(f, a=a[y0:y1, x0:x1].astype('f4'), h=h.tostring(sep='\n'), mjd=m[0] if m else np.nan, exp=float(p.get('EXPTIME', h.get('EXPTIME', np.nan)))); del q, z, a
    z = np.load(f); return z['a'].astype(float), WCS(fits.Header.fromstring(str(z['h']), sep='\n')), float(z['mjd']), float(z['exp'])


class Shot(wc.Im):
    """One image with a map of point-source light. G96 through my cut-out loader, DECam through deframe."""
    def __init__(s, v, r0, d0, G):
        if v['archive'] == 'DECAM':
            a, w, mjd, ex = deframe(v['image'], r0, d0); s.grange = (17, 20.5); s.nmin = 5; mjd = v.get('mjd', mjd); s.exp = ex; old = wc.cut
            class H_: data = np.where(np.isfinite(a), a - np.nanmedian(a), 0) + 5000.; header = w.to_header(relax=True)
            H_.data[(a == 0) | ~np.isfinite(a)] = 0; H_.header['MJD'] = mjd + (ex / 2 / 86400 if np.isfinite(ex) and 'mjd' not in v else 0)
            wc.cut = lambda *q: H_; real = wc.WCS; wc.WCS = lambda h: w
            try: wc.Im.__init__(s, v, r0, d0, G)
            finally: wc.cut = old; wc.WCS = real
        else: wc.Im.__init__(s, v, r0, d0, G)
        sg = s.fw / s.ps / 2.355; h = int(4 * sg) + 2; q = (np.arange(3) - 1) / 3; j = np.arange(-h, h + 1); g = sum(np.exp(-((j[None] + a)**2 + (j[:, None] + b)**2) / 2 / sg**2) for a in q for b in q); g /= g.sum(); n = (g * g).sum()
        t = np.where(s.bad, 0, s.sub); F = fftconvolve(t, g, 'same') / n * s.k * s.ps**2; k = ~s.star; c = 1.4826 * np.median(abs(F[k] - np.median(F[k]))); s.ef = c; s.F = spline_filter(F - np.median(F[k])); s.badw = wc.binary_dilation(s.bad, iterations=2)

    def flux(s, E, N):
        x, y = s.sky2pix(E, N); ny, nx = s.shape; ok = (x > 6) & (x < nx - 7) & (y > 6) & (y < ny - 7); f = map_coordinates(s.F, [y, x], order=3, prefilter=False, mode='nearest'); return np.where(ok & ~s.badw[np.clip(np.rint(y).astype(int), 0, ny - 1), np.clip(np.rint(x).astype(int), 0, nx - 1)], f, np.nan)


g5 = np.arange(-1.5, 1.51, .3); GX, GY = [q.ravel()[np.hypot(*np.meshgrid(g5, g5)).ravel() <= 1.51] for q in np.meshgrid(g5, g5)]


class NightP:
    """One night: images, other nights, and light (G 22 = 1) at places that move with the object."""
    def __init__(s, V, r0, d0, mot, refs, half, name):
        """mot(jd) -> E, N arcsec from (r0, d0), the predicted place."""
        s.name, s.r0, s.d0, s.half = name, r0, d0, half; G = wc.stars(r0, d0); s.G = G; s.why = []
        def ld(v):
            try: return Shot(v, r0, d0, G)
            except Exception as e: s.why.append(f"{v['image']} {e!r}"[:100])
        s.I = [m for m in map(ld, V) if m]; s.R = [m for m in map(ld, refs) if m]
        if not s.I: return
        md = np.median([m.ef for m in s.I]); s.R = [m for m in s.R if m.ef < 3 * md][:10]; s.mot = [mot(m.mjd + 2400000.5) for m in s.I]

    def static(s, E, N):                                    # light always at this sky place, and its error
        f = np.array([m.flux(E, N) for m in s.R]); e = np.array([m.ef for m in s.R]).reshape((-1,) + (1,) * E.ndim); f = np.where(f - np.nanmedian(f, 0) > 4 * e, np.nan, f); w = np.where(np.isfinite(f), 1 / e**2, 0); W = np.maximum(w.sum(0), 1e-9); return np.nansum(np.nan_to_num(f) * w, 0) / W, 1 / np.sqrt(W)

    def at(s, X, Y):
        """Light and error at offsets X, Y from the predicted place; nan on stars (static light over 4 sigma or G under 21)."""
        A, V = [], []
        for m, (a, b) in zip(s.I, s.mot):
            f = m.flux(X + a, Y + b); st, es = s.static(X + a, Y + b); bad = (st > 4 * np.hypot(es, .03)) | (es > .8 * m.ef); A.append(np.where(bad, np.nan, f - st)); V.append(m.ef**2 + es**2)
        A = np.array(A); V = np.array(V); w = np.where(np.isfinite(A), 1 / V, 0); W = w.sum(0); n = (w > 0).sum(0); return np.where(n >= max(1, .6 * len(s.I)), np.nansum(np.nan_to_num(A) * w, 0) / np.maximum(W, 1e-9), np.nan), 1 / np.sqrt(np.maximum(W, 1e-9)), A

    def rand(s, n, rg, lo=12.):
        p = rg.uniform(-s.half, s.half, (n, 2)); return p[np.hypot(*p.T) > lo]


def lists():
    """All Mt Lemmon nights (Aug 2023 to Dec 2025) and DECam frames whose sky holds the predicted place. No image is opened here."""
    N = {}
    for a in np.arange(Time('2023-08-01').jd, Time('2025-12-31').jd, 15.):
        r = sky(Y0, T0, a + 7.5, 'G96')[0]
        for v in fi.catch(r[0], r[1], a, a + 15, radius=.1):
            if v['image'][:3] != 'g96': continue
            N.setdefault(Time(v['jd'], format='jd').iso[:10], {})[v['image']] = v
    out = []
    for d, q in sorted(N.items()):
        V = sorted(q.values(), key=lambda v: v['jd']); jm = float(np.mean([v['jd'] for v in V])); p = sky(Y0, T0, jm, 'G96')[0]; out.append(dict(night=d, archive='G96', jd=jm, ra=round(float(p[0]), 6), dec=round(float(p[1]), 6), images=V))
    J = Time('2024-08-26 06:30').jd; p = sky(Y0, T0, J, 'DECAM')[0]; f = [n for n in frames(*p)]; print('DECam frames holding the place of 26 Aug 2024:', f); json.dump(dict(nights=out, decam=f), open(D / 'nights.json', 'w'))
    for o in out: print(o['night'], len(o['images']), o['images'][0]['exptime'], Time(o['jd'], format='jd').iso[:16], o['ra'], o['dec'])


if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
