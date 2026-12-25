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
    if b not in _tab: t = np.arange(2457200., 2461100., 4.); _tab[b] = CubicSpline(t, bp(b, t))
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


def legacy(ra, de):
    """Legacy Surveys DR10 catalogue sources near a place, through the viewer."""
    try: q = fi.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json', dict(ralo=ra - .0012, rahi=ra + .0012, declo=de - .0011, dechi=de + .0011), tries=2).json(); return [(round(float(np.hypot((a[0] - ra) * np.cos(np.radians(de)), a[1] - de) * 3600), 1), round(22.5 - 2.5 * np.log10(max(f.get('r', 0), 1e-3)), 1)) for a, f in zip(q['rd'], q['fluxes'])]
    except Exception as e: return repr(e)[:60]


def measure():
    J = json.load(open(D / 'nights.json')); rg = np.random.default_rng(3); res = []; B = []; todo = J['nights'] + [dict(night=n, archive='DECAM') for n in J['decam'] if n[-1] == 'i']
    for o in todo:
        f = D / f"res_{o['night'].replace(' ', '_')}.npz"
        if o['archive'] == 'G96':
            r0, d0, jm, V, half, site = o['ra'], o['dec'], o['jd'], o['images'], 320., 'G96'
            C = [v for v in fi.catch(r0, d0, Time('2019-11-20').jd, Time('2026-11-01').jd, radius=1.) if abs(v['jd'] - jm) > 4 and v['image'][:3] == 'g96']; C.sort(key=lambda v: abs(v['jd'] - jm)); C = C[:12]
        else:
            r0, d0 = sky(Y0, T0, Time('2024-08-26 06:30').jd, 'DECAM')[0]; a, w, mj, ex = deframe(o['night'], r0, d0); jm = mj + 2400000.5 + ex / 172800; print(o['night'], 'taken', Time(jm, format='jd').iso[:16], ex); r1 = sky(Y0, T0, jm, 'DECAM')[0]
            if abs(jm - Time('2024-08-26 06:30').jd) > 2: print('  other date, place then', r1, 'arcsec from the cut', (wrap(r1 - [r0, d0]) * 3600).round()); o['jd'] = jm
            r0, d0 = r1; V = [dict(archive='DECAM', image=o['night'], jd=jm, mjd=jm - 2400000.5)]; half, site = 200., 'DECAM'; b = [n for n in frames(r0, d0) if n[-1] in 'irz' and n not in J['decam'][4:6]]; b.sort(key=lambda n: 'irz'.index(n[-1])); C = [dict(archive='DECAM', image=n, jd=jm - 900, mjd=57500.) for n in b[:7]]
        mot = lambda jd: (lambda q: (float(wrap(q[0] - r0) * np.cos(np.radians(d0)) * 3600), float((q[1] - d0) * 3600)))(sky(Y0, T0, jd, site)[0]); N = NightP(V, r0, d0, mot, C, half, o['night'])
        if not N.I or len(N.R) < 2: print(o['night'], 'not usable', len(N.I), len(N.R), N.why[:3]); continue
        P = N.rand(600, rg); X, Y = np.r_[0, P[:, 0]], np.r_[0, P[:, 1]]; F, E, A = N.at(X[:, None] + GX, Y[:, None] + GY); z = F / E; i0 = int(np.argmin(np.hypot(GX, GY))); c = (np.isfinite(z).mean(1) > .7) & np.isfinite(z[:, i0]); q = z[1:][c[1:]]; md, sd = np.nanmedian(q[:, i0]), 1.4826 * np.nanmedian(abs(q[:, i0] - np.nanmedian(q[:, i0]))); sd = max(sd, 1e-3); zz = (z - md) / sd; mx = np.nanmax(np.where(c[:, None], zz, np.nan), 1); r = mx[1:][c[1:]]; k = int(np.nanargmax(zz[0])) if np.isfinite(zz[0]).any() else 0; st, es = N.static(np.array([0.]), np.array([0.])); fb, eb = F[0, k], E[0, k] * sd; g_ = N.G; gd = np.hypot(wrap(g_[:, 0] - r0) * np.cos(np.radians(d0)), g_[:, 1] - d0) * 3600; fw = np.median([m.fw for m in N.I])
        d = dict(night=o['night'], site=site, jd=float(np.mean([m.mjd for m in N.I]) + 2400000.5), ra0=r0, dec0=d0, images=len(N.I), other=len(N.R), fwhm=round(float(fw), 2), G5=round(float(22 - 2.5 * np.log10(5 * np.nanmedian(E[1:, i0]) * sd)), 2), exact=float(zz[0, i0]), best=float(mx[0]), dE=float(GX[k]), dN=float(GY[k]), G=float(22 - 2.5 * np.log10(max(fb, 1e-3))), Gerr=float(1.086 * eb / max(fb, 1e-3)), random=len(r), as_high=int((r >= mx[0]).sum()), covered=bool(not np.isfinite(zz[0, i0])), static_sn=float((st / es)[0]), static_flux=float(st[0]), gaia_near=round(float(gd.min()), 1), each=[round(float(v), 2) for v in (A[:, 0, i0] / np.array([m.ef for m in N.I]))], legacy=legacy(r0, d0), f0=float(F[0, i0]), e0=float(E[0, i0] * sd), off=[[round(float(v), 2) for v in m.off * m.ps] for m in N.I])
        res.append(d); B.append((F[1:, i0][c[1:]] - md * E[1:, i0][c[1:]], E[1:, i0][c[1:]] * sd)); json.dump(res, open(D / 'ground.json', 'w'), indent=1); print({k_: (round(v, 2) if isinstance(v, float) else v) for k_, v in d.items() if k_ not in ('ra0', 'dec0', 'jd', 'off', 'site')}, N.why[:2], flush=True)
    import pickle; pickle.dump(B, open(D / 'rand.pkl', 'wb')); total()


def total():
    import pickle; R = json.load(open(D / 'ground.json')); B = pickle.load(open(D / 'rand.pkl', 'rb')); rg = np.random.default_rng(5); other = ('2023-10-05', '2025-09-21', '2025-10-28', '2025-12-10')
    for nm, sel in (('all Mt Lemmon', lambda r: r['site'] == 'G96'), ('named to me', lambda r: r['site'] == 'G96' and r['night'] not in other), ('not named', lambda r: r['night'] in other)):
        k = [i for i, r in enumerate(R) if sel(r) and not r['covered']]
        if not k: continue
        w = np.array([1 / R[i]['e0']**2 for i in k]); s = sum(R[i]['f0'] * a for i, a in zip(k, w)) / w.sum()**.5; T = []
        for _ in range(1000): j = [rg.integers(len(B[i][0])) for i in k]; f = np.array([B[i][0][q] for i, q in zip(k, j)]); e = np.array([B[i][1][q] for i, q in zip(k, j)]); T.append((f / e**2).sum() / (1 / e**2).sum()**.5)
        T = np.array(T); print(f'SUM {nm}: {len(k)} nights, S/N {s:.1f}, mean light G {22 - 2.5 * np.log10(max(s / w.sum()**.5, 1e-3)):.2f}; 1000 shifted sets: scatter {T.std():.2f}, highest {T.max():.1f}, as high {(T >= s).sum()}')


def fit():
    """Own orbit from own places of nights seen."""
    R = [r for r in json.load(open(D / 'ground.json')) if not r['covered'] and r['best'] >= 4 and r['as_high'] < .01 * r['random']]; jd = np.array([r['jd'] for r in R]); O, tdb = zip(*[observer(np.array([r['jd']]), r['site']) for r in R]); O = np.concatenate(O); tdb = np.concatenate(tdb); ra = np.array([r['ra0'] + r['dE'] / 3600 / np.cos(np.radians(r['dec0'])) for r in R]); de = np.array([r['dec0'] + r['dN'] / 3600 for r in R]); sg = np.array([np.hypot(r['fwhm'] / 2.355 * 1.414 / r['best'], .12) for r in R])
    n = Y0[:3] / np.linalg.norm(Y0[:3]); sc = np.array([.01, .01, .01, 1e-5, 1e-5, 1e-5]); f = lambda p: (lambda q: np.r_[wrap(q[:, 0] - ra) * np.cos(np.radians(de)) * 3600 / sg, (q[:, 1] - de) * 3600 / sg])(radec(Y0 + p * sc, T0, O, tdb)); a = f(np.zeros(6)); print(len(R), 'places; orbit given: chi2', round(float(a @ a), 1), 'for', 2 * len(R), '; rms arcsec', round(float(np.sqrt(np.mean((a * np.r_[sg, sg])**2))), 2))
    if len(R) < 4: return
    s = least_squares(f, np.zeros(6), x_scale='jac'); Cv = np.linalg.pinv(s.jac.T @ s.jac); rg = np.random.default_rng(1); Y = Y0 + rg.multivariate_normal(s.x, Cv, 2000) * sc; Y[0] = Y0 + s.x * sc; E = np.array([elem(y) for y in Y]); print('own orbit: chi2', round(2 * s.cost, 1), 'for', 2 * len(R) - 6)
    for nm, e, b, g in zip(('a', 'e', 'i', 'node', 'q', 'r'), E.T, E[0], elem(Y0)): print(f'  {nm}: {b:.4f}, 95% {np.percentile(e, 2.5):.4f} to {np.percentile(e, 97.5):.4f}; given {g:.4f}')
    print('residuals of the own orbit, arcsec', [(r['night'], round(float(x * q), 2), round(float(y * q), 2)) for r, x, y, q in zip(R, s.fun[:len(R)], s.fun[len(R):], sg)]); np.save(D / 'own.npy', Y0 + s.x * sc)


def elem(y):
    s = body('sun'); h = np.linalg.solve(ROT, y[:3] - s(T0)); v = np.linalg.solve(ROT, y[3:] - s(T0, 1)); r = np.linalg.norm(h); a = 1 / (2 / r - v @ v / GM); L = np.cross(h, v); e = np.sqrt(max(0, 1 - L @ L / GM / a)); return a, e, np.degrees(np.arccos(L[2] / np.linalg.norm(L))), np.degrees(np.arctan2(L[0], -L[1])) % 360, a * (1 - e), r


if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
