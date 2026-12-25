"""P1 on three Mt Lemmon nights as a wide source. Rule: wide_rule.md. Own measurement; only the download part (get, catch, gaia) is taken from follow_img.py."""
import sys, json, io, hashlib, warnings, time, numpy as np
from pathlib import Path
H0 = Path('/home/user/tess-moving-objects'); sys.path[:0] = [str(H0 / 'survey-p'), str(H0), str(H0 / 'survey-p/follow/P1')]
import follow_img as fi, tess_check as tc
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import map_coordinates, gaussian_filter, binary_dilation; from scipy.signal import fftconvolve; from scipy.optimize import least_squares
warnings.filterwarnings('ignore'); D = Path(tc.D); fi.W = D
ST, HS, HM = 1.5, 380., 330.; gs = np.arange(-HS, HS + .1, ST); gm = np.arange(-HM, HM + .1, ST); XM, YM = np.meshgrid(gm, gm); AP = (3, 5, 10, 20); wrap = lambda a: (a + 180) % 360 - 180


def cut(v, ra, de):
    if v['archive'] == 'DECAM':
        a, w, _ = fi.pixels(v, ra, de, 390); h = fits.PrimaryHDU(np.where(np.isfinite(a), a - np.nanmedian(a) + 5000, 0), w.to_header(relax=True)); h.header['MJD'] = v['jd'] - 2400000.5; return h
    f = D / 'cut' / (hashlib.md5(f"{v['image']}{ra:.3f}{de:.3f}".encode()).hexdigest()[:16] + '.fits')
    if not f.exists(): f.write_bytes(fi.get(v['url'], dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', size='13.2arcmin', format='fits'), ok=lambda z: z.content[:6] == b'SIMPLE').content)
    return fits.open(f)[0]


class Im:
    def __init__(s, v, r0, d0, G):
        h = cut(v, r0, d0); s.v, s.a, s.w = v, h.data.astype(float), WCS(h.header); s.mjd = h.header['MJD']; s.r0, s.d0 = r0, d0; ny, nx = s.a.shape; s.shape = s.a.shape
        s.ps = float(np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix)))) * 3600; s.bad = ~np.isfinite(s.a) | (s.a <= 0) | (s.a > 55000); s.bad = binary_dilation(s.bad, iterations=1)
        yr = (s.mjd - 57388.5) / 365.25; r = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); d = G[:, 1] + G[:, 3] * yr / 3.6e6; s.X, s.Y = s.w.all_world2pix(r, d, 0); s.g = G[:, 4]
        s.star = s.bad.copy(); yy, xx = np.mgrid[:ny, :nx]
        for x, y, g in zip(s.X, s.Y, s.g):
            q = int(np.ceil(rad(g) / s.ps)); a, b, c, e = max(0, int(x) - q), min(nx, int(x) + q + 2), max(0, int(y) - q), min(ny, int(y) + q + 2)
            if a < b and c < e: s.star[c:e, a:b] |= np.hypot(xx[c:e, a:b] - x, yy[c:e, a:b] - y) < q
        s.yy, s.xx = yy, xx; s.sub = s.a - s.back(s.a); k = ~s.star; s.sd = 1.4826 * np.median(abs(s.sub[k] - np.median(s.sub[k]))); m, o, fw = [], [], []; R = 8 / s.ps
        for i in np.where((s.X > 12) & (s.X < nx - 13) & (s.Y > 12) & (s.Y < ny - 13) & (s.g > 15) & (s.g < 18.6))[0]:
            t = np.hypot(s.X - s.X[i], s.Y - s.Y[i]) * s.ps; t[i] = 99
            if (((t < 16) & (s.g < s.g[i] + 3)) | ((t < 40) & (s.g < 14))).any(): continue
            a, b = int(round(s.X[i])), int(round(s.Y[i])); c = s.sub[b - 8:b + 9, a - 8:a + 9]; v_, u_ = np.mgrid[-8:9, -8:9]; rr = np.hypot(u_ - s.X[i] + a, v_ - s.Y[i] + b)
            if s.bad[b - 8:b + 9, a - 8:a + 9].any(): continue
            c = c - np.median(c[(rr > R + 1)]); f = c[rr < R].sum(); j = slice(4, 13); p = least_squares(lambda p: (p[0] * np.exp(-((u_[j, j] - p[1])**2 + (v_[j, j] - p[2])**2) / 2 / p[3]**2) + p[4] - c[j, j]).ravel(), [c.max(), 0, 0, 1, 0]).x
            if f > 0 and abs(p[1]) < 4 and abs(p[2]) < 4: m.append(s.g[i] + 2.5 * np.log10(f)); o.append((p[1] + a - s.X[i], p[2] + b - s.Y[i])); fw.append(2.355 * abs(p[3]))
        s.n = len(m)
        if s.n < 8: raise IOError(f'{s.n} stars')
        o = np.array(o); s.off = np.median(o, 0); s.res = 1.4826 * np.median(abs(o - s.off), 0) * s.ps; s.zp = np.median(m); s.zps = 1.4826 * np.median(abs(np.array(m) - s.zp)); s.fw = float(np.median(fw)) * s.ps
        s.k = 10 ** (-.4 * (s.zp - 22)) / s.ps**2; s.e = s.sd * s.k                       # counts -> light of G 22 = 1 per square arcsec

    def back(s, a):                                                    # masked blocks of 120 arcsec, medians, smooth surface
        ny, nx = s.shape; n = max(3, int(round(ny * s.ps / 120))); m = max(3, int(round(nx * s.ps / 120))); B = np.zeros((n, m))
        for j in range(n):
            for i in range(m):
                t = (slice(j * ny // n, (j + 1) * ny // n), slice(i * nx // m, (i + 1) * nx // m)); q = a[t][~s.star[t]]; B[j, i] = np.median(q) if q.size > 300 else np.nan
        B[np.isnan(B)] = np.nanmedian(B); return map_coordinates(B, [(s.yy + .5) * n / ny - .5, (s.xx + .5) * m / nx - .5], order=1, mode='nearest')

    def sky2pix(s, E, N, r0=None, d0=None):
        g = np.linspace(-400, 400, 9); a, b = [q.ravel() for q in np.meshgrid(g, g)]; r0, d0 = s.r0, s.d0; x, y = s.w.all_world2pix(r0 + a / 3600 / np.cos(np.radians(d0)), d0 + b / 3600, 0); Bf = lambda a, b: (np.ones_like(a), a, b, a * a, a * b, b * b); c = np.linalg.lstsq(np.stack(Bf(a, b), 1), np.c_[x, y] + s.off, rcond=None)[0]; T = Bf(E, N); return [sum(c[k, i] * T[k] for k in range(6)) for i in (0, 1)]

    def read(s, E, N, add=None):
        """Light per square arcsec and usable flag at sky offsets; add: extra counts put in before the background step."""
        a = s.sub if add is None else s.a + add - s.back(s.a + add); x, y = s.sky2pix(E, N); ny, nx = s.shape; ok = (x > 2) & (x < nx - 3) & (y > 2) & (y < ny - 3); f = map_coordinates(a, [y, x], order=1, mode='nearest') * s.k
        return f, ok & ~s.bad[np.clip(np.rint(y).astype(int), 0, ny - 1), np.clip(np.rint(x).astype(int), 0, nx - 1)]


rad = lambda g: 10 + 7 * (16 - g) if g < 16 else 6. if g < 18.5 else 4.5 if g < 20 else 3.5         # mask radius, arcsec
FWM = lambda w, f: np.hypot(w, f) / 2.355


def plate(jds):
    """P1 from Mt Lemmon at UTC JDs: state from the search orbit fitted to its own positions, carried on two-body."""
    from search import geom; from scipy.interpolate import CubicSpline; from astropy.coordinates import get_body_barycentric as gb, EarthLocation; from scipy.integrate import solve_ivp; import astropy.units as u
    p, tref = tc.peak(); A = np.load(H0 / 'data/obs_-95_3558.5_3585.4.npy'); obs = CubicSpline(A[:, 0] - 2457000, A[:, 1:]); w = tc.wcs(); T = geom.Tile(w, p['tx'] + 128, p['ty'] + 128, np.array([tref]), obs, tref)
    t = np.linspace(3559.6, 3584.2, 25); P0 = T.R0 + p['delta'] * T.n; r = np.linalg.norm(P0); s = np.radians(w.all_pix2world(tc.path(t), 0)); d = np.stack([np.cos(s[:, 1]) * np.cos(s[:, 0]), np.cos(s[:, 1]) * np.sin(s[:, 0]), np.sin(s[:, 1])], 1)
    V = p['va'] * T.e + p['vb'] * T.q; dt = (t - tref)[:, None]; di = (P0 + V * dt - .5 * geom.GM * P0 / r**3 * dt**2 - obs(t)) @ T.n; X = obs(t) + d * (di / (d @ T.n))[:, None]; c = np.linalg.lstsq(np.c_[np.ones(25), dt], X + .5 * geom.GM * P0 / r**3 * dt**2, rcond=None)[0]; out = []; L = EarthLocation.from_geodetic(-110.7917 * u.deg, 32.4420 * u.deg, 2791 * u.m)
    for jd in jds:
        T_ = Time(jd, format='jd', scale='utc'); O = (gb('earth', T_.tdb) - gb('sun', T_.tdb)).xyz.to_value('au') + L.get_gcrs_posvel(T_)[0].xyz.to_value('au'); b = T_.tdb.jd - 2457000 - tref
        y = solve_ivp(lambda _, y: np.r_[y[3:], -geom.GM * y[:3] / np.linalg.norm(y[:3])**3], (0, b), np.r_[c[0], c[1]], rtol=1e-10, atol=1e-12).y[:3, -1]; v = y - O; v /= np.linalg.norm(v); out.append((np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2]))))
    return np.array(out)


def stars(r0, d0):                                          # the Harvard copy sometimes answers with an empty list: ask again, a little beside
    for k in range(6):
        try: return fi.gaia(round(r0, 2) - .01 * (k % 3), round(d0, 2), .17 + .01 * k)
        except IOError as e: print('Gaia', e, flush=True); time.sleep(5)
    raise IOError('Gaia list')


class Night:
    """One night: images, reference stack, masks. pos: JD -> ra, de of the mover."""
    def __init__(s, V, r0, d0, pos, name, refs=None):
        s.name, s.r0, s.d0 = name, r0, d0; G = stars(r0, d0); G = G[np.isfinite(G[:, 4])]; s.I = []; s.why = []
        def ld(v):
            try: return Im(v, r0, d0, G)
            except Exception as e: s.why.append(f"{v['image']} {e!r}"[:90])
        s.I = [m for m in map(ld, V) if m]; jm = np.mean([v['jd'] for v in V]); C = refs if refs is not None else [v for v in fi.catch(r0, d0, Time('2019-11-20').jd, Time('2026-11-01').jd, radius=3.) if abs(v['jd'] - jm) > 4 and v['image'][:3] == 'g96']; C.sort(key=lambda v: abs(v['jd'] - jm)); R = [m for m in map(ld, C[:12]) if m]; md = np.median([m.e for m in s.I]); R = [m for m in R if m.e < (2 if refs is None else 4) * md][:10]; s.R = R
        X, Y = np.meshgrid(gs, gs); f = []; o = []
        for m in R: a, b = m.read(X, Y); f.append(np.where(b, a, np.nan)); o.append(m.e)
        f = np.array(f); o = np.array(o)[:, None, None]; f = np.where(f - np.nanmedian(f, 0) > 5 * o, np.nan, f); W_ = np.where(np.isfinite(f), 1 / o**2, 0); s.ref = np.nansum(f * W_, 0) / np.maximum(W_.sum(0), 1e-9); z = s.ref * np.sqrt(W_.sum(0))
        mk = W_.sum(0) < .4 * W_.max(axis=(1, 2)).sum(); e, n = wrap(G[:, 0] - r0) * np.cos(np.radians(d0)) * 3600, (G[:, 1] - d0) * 3600
        for a, b, g in zip(e, n, G[:, 4]):
            r = rad(g); i0, i1, j0, j1 = [int(np.clip((q + HS) / ST, 0, len(gs))) for q in (a - r, a + r + 2, b - r, b + r + 2)]
            if i0 < i1 and j0 < j1: mk[j0:j1, i0:i1] |= np.hypot(X[j0:j1, i0:i1] - a, Y[j0:j1, i0:i1] - b) < r
        q = ~mk; s.mk = mk | left(z, q); s.eref = 1 / np.sqrt(np.median(W_.sum(0)[q])); s.pos = pos([m.mjd + 2400000.5 for m in s.I]); s.pos = np.stack([wrap(s.pos[:, 0] - r0) * np.cos(np.radians(d0)) * 3600, (s.pos[:, 1] - d0) * 3600], 1)
        for m in s.I: print(f"{m.v['image'][:32]} header {Time(m.mjd, format='mjd').iso[:19]} UTC, list minus header {(m.v['jd'] - 2400000.5 - m.mjd) * 86400:.1f} s; {m.n} Gaia stars, offset {(m.off * m.ps).round(2)} arcsec (taken out), scatter {m.res.round(2)}, seeing {m.fw:.1f}, zero point scatter {m.zps:.2f}, 5 sigma point G {22 - 2.5 * np.log10(5 * m.e * m.ps * np.sqrt(4 * np.pi) * m.fw / 2.355):.2f}")
        print(name, 'centre', r0, d0, '; motion from first to last arcsec', (s.pos[-1] - s.pos[0]).round(1), '; TESS orbit minus centre at mid', s.pos.mean(0).round(1), '; other nights', len(R), 'masked', round(float(s.mk.mean()), 2), s.why[:3], flush=True)

    def stack(s, plants=None):
        """Weighted sums D, W on the moving grid. plants: list of (E, N, light, FWHM) relative to the mover's centre."""
        A, K, e = [], [], []; mv = s.pos - s.pos.mean(0)
        for m, q in zip(s.I, mv):
            add = None
            if plants:
                add = np.zeros(m.shape); x, y = m.sky2pix(np.array([p[0] + q[0] for p in plants]), np.array([p[1] + q[1] for p in plants]))
                for (_, _, F, w), a, b in zip(plants, x, y):
                    sg = FWM(w, m.fw) / m.ps; h = int(5 * sg) + 2; i0, i1, j0, j1 = max(0, int(a) - h), min(m.shape[1], int(a) + h), max(0, int(b) - h), min(m.shape[0], int(b) + h)
                    if i0 < i1 and j0 < j1: add[j0:j1, i0:i1] += F / m.k / m.ps**2 / (2 * np.pi * sg**2) * np.exp(-((m.xx[j0:j1, i0:i1] - a)**2 + (m.yy[j0:j1, i0:i1] - b)**2) / 2 / sg**2)
            E, N = XM + q[0], YM + q[1]; f, ok = m.read(E, N, add); i, j = (E + HS) / ST, (N + HS) / ST; f = f - map_coordinates(s.ref, [j, i], order=1, mode='nearest'); ok &= ~s.mk[np.clip(np.rint(j).astype(int), 0, len(gs) - 1), np.clip(np.rint(i).astype(int), 0, len(gs) - 1)]; A.append(np.where(ok, f, np.nan)); e.append(m.e)
        A = np.array(A); e = np.array(e)[:, None, None]; A = np.where(A - np.nanmedian(A, 0) > 5 * e, np.nan, A) if len(A) > 2 else A; W = np.where(np.isfinite(A), 1 / (e**2 + s.eref**2), 0); return np.nansum(np.nan_to_num(A) * W, 0), W.sum(0)


def left(z, q):                                              # faint galaxies and star remains in the reference stack
    g = gaussian_filter(np.where(q, z, 0.), 1.); m = np.median(g[q]); return binary_dilation(g - m > 4.5 * 1.4826 * np.median(abs(g[q] - m)), iterations=1)


def circ(r): h = int(r / ST) + 1; u = (np.arange(-h, h + 1)) * ST; a = (np.arange(4) - 1.5) / 4 * ST; return sum((np.hypot(u[None] + p, u[:, None] + q) < r) * 1. for p in a for q in a) / 16


def maps(S):
    """Aperture light over its error for a list of (D, W); coverage of each aperture."""
    D_, W = sum(q[0] for q in S), sum(q[1] for q in S); full = np.percentile(W, 95); z = []; f = []
    for r in AP: k = circ(r); a = fftconvolve(D_, k, 'same'); b = np.maximum(fftconvolve(W, k, 'same'), 1e-9); ok = b > .5 * full * k.sum(); z.append(np.where(ok, a / np.sqrt(b), np.nan)); f.append(np.where(ok, a / b * np.pi * r * r, np.nan))
    return np.array(z), np.array(f)


def regions(gap=36.): g = np.arange(-8, 9) * gap; return [(x, y) for x in g for y in g if np.hypot(x, y) >= 50 and max(abs(x), abs(y)) < HM - 38]


def top(z, x, y, R=15.):
    i, j = int(round((x + HM) / ST)), int(round((y + HM) / ST)); h = int(R / ST) + 1; t = (slice(j - h, j + h + 1), slice(i - h, i + h + 1)); m = np.hypot(XM[t] - gm[i], YM[t] - gm[j]) <= R + .01; q = z[(slice(None),) + t][:, m]
    return np.where(np.isfinite(q).mean(1) >= .6, np.nanmax(np.where(np.isfinite(q), q, -99), 1), np.nan)


class Ruler:
    """Comparison regions: chance for each circle and for the set."""
    def __init__(s, z, R=15., gap=36.):
        s.R = R; s.n = np.array([1.4826 * np.nanmedian(abs(q - np.nanmedian(q))) for q in z]); s.b = np.array([np.nanmedian(q) for q in z]); s.xy = regions(gap); M = np.array([top(s.norm(z), x, y, R) for x, y in s.xy]); k = np.isfinite(M).all(1); s.xy = [q for q, a in zip(s.xy, k) if a]; s.M = M[k]; s.med = np.median(s.M, 0); s.sc = 1.4826 * np.median(abs(s.M - s.med), 0); s.T = ((s.M - s.med) / s.sc).max(1)
    def norm(s, z): return (z - s.b[:, None, None]) / s.n[:, None, None]
    def at(s, z, x=0., y=0.):
        m = top(s.norm(z), x, y, s.R); T = np.nanmax((m - s.med) / s.sc); n = len(s.T) + 1; return dict(sn=m, T=T, chance=(1 + (s.T >= T).sum()) / n, each=(1 + (s.M >= m).sum(0)) / n)


def show(tag, r, ru): print(f"{tag}: S/N in 3,5,10,20 arcsec {r['sn'].round(1)} (middle of {len(ru.T)} other regions {ru.med.round(1)}), chance each {r['each'].round(3)}, WHOLE SET {r['chance']:.3f}", flush=True)


def plants(NN, ru, S0, V=(20.3, 20.8, 21.3, 21.8, 22.3), wd=(0, 5, 10, 20), sets=2):
    rg = np.random.default_rng(7); out = {}
    for w in wd:
        for m in V:
            got = []; ea = []
            for q in range(sets):
                P = []; C = []
                for x, y in [(a + 54 * q, b + 54 * q) for a in np.arange(-3, 3) * 108. + 0 for b in np.arange(-3, 3) * 108.]:
                    if np.hypot(x, y) < 50 or max(abs(x), abs(y)) > HM - 45 or not np.isfinite(top(ru.norm(S0), x, y)).all(): continue
                    r, t = 10 * np.sqrt(rg.uniform()), rg.uniform(0, 6.28); P.append((x + r * np.cos(t), y + r * np.sin(t), 10 ** (-.4 * (m - 22)), w)); C.append((x, y))
                z = maps([n.stack(P) for n in NN])[0]
                for c in C: a = ru.at(z, *c); got.append(a['chance'] < .01); ea.append(a['each'] < .01)
            out[f'{w},{m}'] = (len(got), float(np.mean(got)), np.mean(ea, 0).tolist()); print(f'planted FWHM {w} arcsec, G {m}: {len(got)} tries, found {np.mean(got):.0%}; by circle 3,5,10,20: {[f"{e:.0%}" for e in np.mean(ea, 0)]}', flush=True)
    return out


def p1():
    L = json.load(open(H0 / 'survey-p/follow/P1/list.json'))['images']; PL = json.load(open(H0 / 'survey-p/follow/P1/places.json'))['places'][1:4]; NN = []
    for pl in PL: NN.append(Night([v for v in L if v['image'].startswith('g96_' + pl['utc'][:10].replace('-', ''))], pl['ra'], pl['dec'], plate, pl['utc'][:10]))
    S = [n.stack() for n in NN]; z, f = maps(S); ru = Ruler(z); r = ru.at(z); show('P1, three nights, 15 arcsec', r, ru); np.savez(D / 'wide.npz', z=z, f=f)
    i = len(gm) // 2; print('light at the exact place in units of G 22:', f[:, i, i].round(2), 'field scatter', [round(float(1.4826 * np.nanmedian(abs(q - np.nanmedian(q)))), 2) for q in f], '; G 21.3 is 1.91')
    for n, s in zip(NN, S): q = maps([s])[0]; u = Ruler(q); show('  ' + n.name + ' alone (extra)', u.at(q), u)
    u = Ruler(z, 30., 64.); show('  three nights, 30 arcsec (extra)', u.at(z), u); known(NN); return plants(NN, ru, z)


def known(NN):
    """Known asteroids in the same images: right clock and right sky?"""
    for n in NN:
        T = Time(np.mean([m.mjd for m in n.I]), format='mjd'); h = lambda x, k: (lambda s: f'{int(s // 3600):02d}-{int(s % 3600 // 60):02d}-{s % 60:04.1f}')(x / k * 3600)
        q = fi.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', {'sb-kind': 'a', 'mpc-code': 'G96', 'obs-time': T.iso[:19].replace(' ', '_'), 'fov-ra-center': h(n.r0, 15), 'fov-dec-center': h(n.d0, 1), 'fov-ra-hwidth': '0.085', 'fov-dec-hwidth': '0.085', 'two-pass': 'true', 'mag-required': 'true', 'suppress-first-pass': 'true'}, tries=2).json(); old = n.pos.copy()
        for a in q.get('data_second_pass', []):
            hh = [float(x) for x in a[1].split(':')]; dd = [float(x) for x in a[2].replace("'", ' ').replace('"', ' ').split()]; ra = 15 * (hh[0] + hh[1] / 60 + hh[2] / 3600); de = np.sign(dd[0]) * (abs(dd[0]) + dd[1] / 60 + dd[2] / 3600); e, o = wrap(ra - n.r0) * np.cos(np.radians(n.d0)) * 3600, (de - n.d0) * 3600; V = float(a[6])
            if V > 21.7 or max(abs(e), abs(o)) > 290: continue
            n.pos = np.array([[float(a[7]), float(a[8])]]) * ((np.array([m.mjd for m in n.I]) - T.mjd) * 24)[:, None]; z, f = maps([n.stack()]); ru = Ruler(z); y = ru.norm(z); g = np.hypot(XM - e, YM - o) < 6; b = np.where(g & np.isfinite(y[0]), y[0], -99); k = np.unravel_index(b.argmax(), b.shape); print(f'known {a[0]} V {V} on {n.name}: best 3 arcsec circle S/N {b.max():.1f} at {XM[k] - e:+.1f}, {YM[k] - o:+.1f} arcsec from JPL; G there {22 - 2.5 * np.log10(max(f[1][k], 1e-3)):.2f}', flush=True)
        n.pos = old


def okyrhoe():
    L = json.load(open(H0 / 'survey-p/follow/realOkyrhoe/list.json'))['images']; PL = [p for p in json.load(open(H0 / 'survey-p/follow/realOkyrhoe/places.json'))['places'] if p['utc'][:10] in ('2021-09-10', '2021-09-11')]; NN = []
    def eph(jds):
        r = fi.get('https://ssd.jpl.nasa.gov/api/horizons.api', dict(format='text', COMMAND="'52872;'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'G96@399'", TLIST="'" + ' '.join(f'{j:.6f}' for j in jds) + "'", QUANTITIES="'1,9'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'")).text; q = [[c for c in l.split(',')] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; print('JPL', q[0][3:6]); return np.array([[float(c[3]), float(c[4])] for c in q])
    for pl in PL: NN.append(Night([v for v in L if v['image'].startswith('g96_' + pl['utc'][:10].replace('-', ''))], pl['ra'], pl['dec'], eph, pl['utc'][:10]))
    S = [n.stack() for n in NN]
    for n, s in zip(NN, S):
        z, f = maps([s]); u = Ruler(z); show('Okyrhoe ' + n.name, u.at(z), u); y = np.where(np.hypot(XM, YM) < 25, np.nan_to_num(u.norm(z)[0], nan=-99), -99); k = np.unravel_index(y.argmax(), y.shape); print('  best place minus JPL arcsec', (np.array([XM[k], YM[k]]) - n.pos.mean(0)).round(1), 'G in the four circles', (22 - 2.5 * np.log10(np.maximum(f[:, k[0], k[1]], 1e-3))).round(2))
    z, f = maps(S); u = Ruler(z); show('Okyrhoe, two nights, common offset', u.at(z), u)


def extra():
    """Not part of the rule: centres from the search orbit itself; 9 and 24 September only; planted sources whose place differs from night to night."""
    L = json.load(open(H0 / 'survey-p/follow/P1/list.json'))['images']; PL = json.load(open(H0 / 'survey-p/follow/P1/places.json'))['places'][1:4]; NN = [Night([v for v in L if v['image'].startswith('g96_' + pl['utc'][:10].replace('-', ''))], pl['ra'], pl['dec'], plate, pl['utc'][:10]) for pl in PL]; S = [n.stack() for n in NN]; z = maps(S)[0]; ru = Ruler(z); q = maps(S[:2])[0]; u = Ruler(q); show('9 and 24 September only', u.at(q), u)
    sh = []
    for n, (a, b) in zip(NN, S): e, o = [int(round(v / ST)) for v in n.pos.mean(0)]; sh.append((np.roll(a, (-o, -e), (0, 1)), np.roll(b, (-o, -e), (0, 1))))
    q = maps(sh)[0]; u = Ruler(q); show('centres from the search orbit', u.at(q), u); rg = np.random.default_rng(11)
    for m in (21.3, 20.8):
        for w in (0, 5, 10, 20):
            got = []
            for k in range(2):
                C = [(x + 54 * k, y + 54 * k) for x in np.arange(-3, 3) * 108. for y in np.arange(-3, 3) * 108.]; C = [c for c in C if np.hypot(*c) >= 50 and max(map(abs, c)) <= HM - 45 and np.isfinite(top(ru.norm(z), *c)).all()]; sg = (4, 4, 10); O = [rg.normal(0, s, (len(C), 2)) for s in sg]
                zz = maps([n.stack([(x + a, y + b, 10 ** (-.4 * (m - 22)), w) for (x, y), (a, b) in zip(C, o)]) for n, o in zip(NN, O)])[0]; got += [ru.at(zz, *c)['chance'] < .01 for c in C]
            print(f'nights scattered by 4, 4, 10 arcsec per axis: FWHM {w}, G {m}: {len(got)} tries, found {np.mean(got):.0%}', flush=True)


def decam():
    """Support only, outside the rule: one DECam i image of 26 August 2024, region 141 arcsec."""
    J = H0 / 'survey-p/follow/P1/'; v = [q for q in json.load(open(J / 'list.json'))['images'] if q['archive'] == 'DECAM'][0]; pl = json.load(open(J / 'places.json'))['places'][0]; r0, d0 = pl['ra'], pl['dec']
    q = fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=r0 - .001, rahi=r0 + .001, declo=d0 - .001, dechi=d0 + .001, layer='ls-dr11')).json()['polys']; nm = [n['name'] for n in q if n['name'].startswith('decam') and n['name'] != v['ccd'] and n['name'][-1] in 'riz' and abs(int(n['name'].split()[1].split('-')[0]) - 1321811) > 3000]; nm.sort(key=lambda n: 'irz'.index(n[-1])); print(len(nm), 'other DECam images', nm[:9])
    R = [dict(archive='DECAM', layer='ls-dr11', ccd=n, image=n, jd=v['jd'] - 900) for n in nm[:9]]; n = Night([v], r0, d0, lambda j: np.array([[r0, d0]] * len(j)), 'DECam 2024-08-26', refs=R); z, f = maps([n.stack()]); u = Ruler(z); y = u.norm(z); g = np.hypot(XM, YM) < 141; print('usable share of the region', np.isfinite(y[1])[g].mean().round(2), 'light G 21.3 = 1.91; field scatter', [round(float(1.4826 * np.nanmedian(abs(q - np.nanmedian(q)))), 3) for q in f])
    for k, r in enumerate(AP):
        a = np.where(g & np.isfinite(y[k]), y[k], -99); out = []
        for _ in range(4): i = np.unravel_index(a.argmax(), a.shape); out.append((XM[i], YM[i], round(float(a[i]), 1), round(float(22 - 2.5 * np.log10(max(f[k][i], 1e-3))), 2))); a[np.hypot(XM - XM[i], YM - YM[i]) < max(15, r)] = -99
        print(f'circle {r}: E, N, S/N, G-like magnitude', out, flush=True)


if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
