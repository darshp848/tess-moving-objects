"""Second, independent look at P1 in TESS S83 1-4. Steps: get (cube bytes -> hour bins), then the analysis.
Own code: does not use search/clean.py or search/stack.py. Data from the public MAST cube on S3 (HTTP Range)."""
import sys, json, io, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
D = '/home/user/p1data/'; URL = 'https://stpubdata.s3.amazonaws.com/tess/public/mast/tess-s0083-1-4-cube.fits'
NT, NX, NY, OFF = 10505, 2136, 2078, 5760            # OFF is checked in head()
X0, X1, Y0, Y1 = 1340, 1735, 100, 176                 # trimmed columns, 0-based rows
S = requests.Session()


def rng(a, b):
    for i in range(6):
        try:
            r = S.get(URL, headers={'Range': f'bytes={a}-{b-1}'}, timeout=90)
            if r.status_code == 206 and len(r.content) == b - a: return r.content
        except Exception as e: print('retry', a, type(e).__name__, flush=True)
        time.sleep(2 ** i)
    raise RuntimeError('range failed')


def head():
    from astropy.io import fits
    h = rng(0, 28800); p = h.find(b'XTENSION'); e = h.find(b'END' + b' ' * 77, p); off = (e // 2880 + 1) * 2880
    n = NT * NX * NY * 8; end = off + (n + 2879) // 2880 * 2880
    size = int(S.head(URL, timeout=30).headers['Content-Length']); tab = rng(end, size)
    T = fits.HDUList.fromstring(fits.PrimaryHDU().header.tostring().encode() + tab)[1]
    d = T.data; print('offset', off, 'table', len(d), T.columns.names[:200])
    k = ['TSTART', 'TSTOP', 'DQUALITY', 'BARYCORR'] + [c for c in T.columns.names if c in ('FFIINDEX',)]
    np.savez(D + 'times.npz', off=off, **{q: np.array(d[q]) for q in k if q in T.columns.names})
    i = len(d) // 2; json.dump({c: (d[c][i].item() if hasattr(d[c][i], 'item') else str(d[c][i])) for c in T.columns.names}, open(D + 'midhdr.json', 'w'))


def bins():
    z = np.load(D + 'times.npz'); t = (z['TSTART'] + z['TSTOP']) / 2; q = z['DQUALITY']
    use = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 256 | 2048)) == 0; use &= np.isfinite(t) & (t > 1000)
    b = np.floor((t - np.nanmin(t[use])) * 24).astype(int); b[~use] = -1
    ids = [i for i in range(b.max() + 1) if (b == i).sum() >= 9]
    return t, q, [np.where(b == i)[0] for i in ids]


def get():
    t, q, B = bins(); off = int(np.load(D + 'times.npz')['off']); nx = X1 - X0
    def row(y):
        a = off + ((y * NX + X0 + 44) * NT) * 8; v = np.frombuffer(rng(a, a + nx * NT * 8), '>f4').reshape(nx, NT, 2)[..., 0].astype('f4')
        o = np.full((len(B), nx), np.nan, 'f4')
        for i, k in enumerate(B):                        # trimmed mean in time: drops cosmic rays
            s = np.sort(v[:, k], 1); c = max(1, len(k) // 8); o[i] = s[:, c:-c].mean(1)
        return y, o
    out = np.zeros((len(B), Y1 - Y0, nx), 'f4'); t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        for n, (y, o) in enumerate(ex.map(row, range(Y0, Y1))):
            out[:, y - Y0] = o
            if n % 8 == 0: print('row', y, round(time.time() - t0), 's', flush=True)
    np.savez(D + 'cube.npz', c=out, t=np.array([t[k].mean() for k in B]), n=np.array([len(k) for k in B]))


REPO = '/home/user/tess-moving-objects/'; sys.path.insert(0, REPO)


def peak():
    d = json.load(open(REPO + 'results/part-p/s0083_1_4.json')); return [p for p in d['peaks']['fwd'] if abs(p['x'] - 1539.92) < .05][0], d['tref']


def wcs():
    """WCS of the middle frame, for trimmed 0-based columns and 0-based rows (own reading of the header)."""
    from astropy.io import fits; from astropy.wcs import WCS
    h = json.load(open(D + 'midhdr.json')); H = fits.Header()
    for k, v in h.items():
        if k.split('_')[0] in ('A', 'B', 'AP', 'BP', 'CTYPE1', 'CTYPE2', 'CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'CD1', 'CD2', 'RADESYS', 'WCSAXES') and k not in ('A_DMAX', 'B_DMAX'): H[k] = v
    H['CRPIX1'] = H['CRPIX1'] - 44; return WCS(H)


def path(t):
    """P1's track in pixels at times t, same orbit parameters as the search. Orbit geometry from search/geom.py."""
    from search import geom
    p, tref = peak(); f = REPO + 'data/obs_-95_3558.5_3585.4.npy'; A = np.load(f)
    from scipy.interpolate import CubicSpline
    obs = CubicSpline(A[:, 0] - 2457000, A[:, 1:]); T = geom.Tile(wcs(), p['tx'] + 128, p['ty'] + 128, np.asarray(t), obs, tref)
    return T.path(p['delta'], p['va'], p['vb']) + [p['x'], p['y']]


def gaia():
    import re
    f = D + 'gaia.npy'; out = []
    try: return np.load(f)
    except OSError: pass
    for ra, de in ((1.4, 9.68), (.62, 9.41), (359.8, 9.08)):
        for k in range(5):
            r = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={ra:.4f}{de:+.4f}&-c.rm=35&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,RPmag&-out.max=50000&RPmag=%3C14.5', timeout=90).text
            q = [l.split('\t') for l in r.splitlines() if l[:1].isdigit()]
            if len(q) > 3: break
            time.sleep(5)
        out += [[float(v) if v.strip() else 0. for v in l] for l in q]; print('gaia', ra, len(q))
    np.save(f, np.unique(np.array(out), axis=0)); return np.load(f)


def wcscheck():
    """Centroids of Gaia stars in the median image against the WCS."""
    from scipy.optimize import least_squares
    z = np.load(D + 'cube.npz'); im = np.median(z['c'], 0); G = gaia(); w = wcs(); y = 8.7
    r = G[:, 0] + G[:, 2] / 3.6e6 * y / np.cos(np.radians(G[:, 1])); d = G[:, 1] + G[:, 3] / 3.6e6 * y; X, Y = w.all_world2pix(np.c_[r, d], 0).T; out = []
    for i in np.where((X > X0 + 4) & (X < X1 - 5) & (Y > Y0 + 4) & (Y < Y1 - 5) & (G[:, 4] > 8) & (G[:, 4] < 13))[0]:
        s = np.hypot(X - X[i], Y - Y[i]); s[i] = 99
        if ((s < 5) & (G[:, 4] < G[i, 4] + 2.5)).any(): continue
        a, b = int(round(X[i])) - X0, int(round(Y[i])) - Y0; c = im[b - 2:b + 3, a - 2:a + 3]; v, u = np.mgrid[-2:3, -2:3]
        f = lambda p: (p[0] * np.exp(-((u - p[1])**2 + (v - p[2])**2) / 2 / p[3]**2) + p[4] - c).ravel()
        q = least_squares(f, [c.max() - c.min(), 0, 0, .8, c.min()], bounds=([0, -2, -2, .4, -1e5], [1e7, 2, 2, 3, 1e6])).x
        out.append([X[i], Y[i], a + X0 + q[1] - X[i], b + Y0 + q[2] - Y[i], q[3], G[i, 4], -2.5 * np.log10(q[0] * 2 * np.pi * q[3]**2)])
    o = np.array(out); zp = np.median(o[:, 5] - o[:, 6]); print('WCS stars', len(o), 'median dx dy px', np.median(o[:, 2:4], 0).round(3), 'scatter', (1.48 * np.median(abs(o[:, 2:4] - np.median(o[:, 2:4], 0)), 0)).round(3), 'sigma px', np.median(o[:, 4]).round(3), 'zero point RP', zp.round(2)); return zp


def clean(c, npc=5, keep=False):
    """Own star subtraction: pixel median, background in blocks per bin, then a clipped low-rank fit (pointing, scattered light)."""
    from scipy.ndimage import median_filter, zoom
    T, H, W = c.shape; med = np.median(c, 0); r = c - med; r -= np.median(r, (1, 2), keepdims=True)
    M = r.reshape(T, -1).copy(); sp = 1.48 * np.median(abs(M), 0) + 1e-3 * np.maximum(med.ravel(), 1) + .3
    for _ in range(3):                                    # low-rank part, outliers clipped so that movers do not enter it
        U, S_, V = np.linalg.svd(M / sp, full_matrices=False); L = (U[:, :npc] * S_[:npc]) @ V[:npc] * sp; d = r.reshape(T, -1) - L; s = 1.48 * np.median(abs(d), 0) + .05; M = L + np.clip(d, -2.5 * s, 2.5 * s)
    d = d.reshape(T, H, W)
    for k in range(T): d[k] -= median_filter(d[k], (17, 17), mode='nearest')      # leftover background; the mover is 2 px wide, so untouched
    half = np.arange(T) < T // 2                            # slow changes of a pixel: straight line in time, clipped
    sp = 1.48 * np.median(abs(d - np.median(d, 0)), 0) + .02; d -= np.median(d, 0); st = 1.48 * np.median(abs(d / sp), (1, 2)); st /= np.median(st)
    var = (sp[None] * st[:, None, None])**2; bad = abs(d) > 6 * np.sqrt(var); d = np.clip(d, -6 * np.sqrt(var), 6 * np.sqrt(var))
    var = np.where(sp > 4 * np.median(sp), 1e12, var); return d.astype('f4'), var.astype('f4')


def kern(Q, t, A, half=5):
    """Source shape per bin (motion inside the bin in three steps) round the rounded place."""
    from search import prf
    c = np.rint(Q[1]).astype(int); K = 0
    for k in range(3): K = K + prf.stamp(A, Q[k][:, 0] - c[:, 0], Q[k][:, 1] - c[:, 1], half) / 3
    return c, K


def sums(d, var, c, K, B=26):
    """Per bin: matched-filter numerator and weight at whole-pixel offsets (dy, dx) up to B from the path."""
    from scipy.signal import fftconvolve
    T, H, W = d.shape; N = np.zeros((T, 2 * B + 1, 2 * B + 1), 'f4'); G = N.copy(); h = K.shape[1] // 2; iv = 1 / var
    for k in range(T):
        x, y = c[k, 0] - X0, c[k, 1] - Y0; R = B + h; I = np.zeros((2, 2 * R + 1, 2 * R + 1), 'f4')
        a0, a1, b0, b1 = max(0, y - R), min(H, y + R + 1), max(0, x - R), min(W, x + R + 1)
        I[0, a0 - y + R:a1 - y + R, b0 - x + R:b1 - x + R] = (d[k] * iv[k])[a0:a1, b0:b1]; I[1, a0 - y + R:a1 - y + R, b0 - x + R:b1 - x + R] = iv[k][a0:a1, b0:b1]
        f = K[k][::-1, ::-1]; N[k] = fftconvolve(I[0], f, 'valid'); G[k] = fftconvolve(I[1], f * f, 'valid')
    return N, np.maximum(G, 0)


def score(N, G, sel=slice(None)):
    n, g = N[sel].sum(0), G[sel].sum(0); return n / np.sqrt(np.maximum(g, 1e-9)), n / np.maximum(g, 1e-9), g


def summary(N, G, sel=slice(None), B=26, tag=''):
    """S/N of the centre against other parallel paths (over 5 px away, at least 60% of the weight)."""
    z, f, g = score(N, G, sel); v, u = np.mgrid[-B:B + 1, -B:B + 1]; o = (np.hypot(u, v) > 5) & (g > .6 * g[B, B]); sd = 1.48 * np.median(abs(z[o] - np.median(z[o]))); m = z[B - 1:B + 2, B - 1:B + 2]
    return dict(tag=tag, z=round(float((z[B, B] - np.median(z[o])) / sd), 2), raw=round(float(z[B, B]), 2), noise=round(float(sd), 2), std=round(float((z[B, B] - z[o].mean()) / z[o].std()), 2), paths=int(o.sum()), best_other=round(float(((z[o] - np.median(z[o])) / sd).max()), 2), flux=round(float(f[B, B]), 3))


def paths3(t): return [path(t - 1 / 72), path(t), path(t + 1 / 72)]


def ast_mask(t, vmax=20., rad=3.):
    from scipy.interpolate import CubicSpline
    m = np.zeros((len(t), Y1 - Y0, X1 - X0), bool); v, u = np.mgrid[Y0:Y1, X0:X1]
    for o in json.load(open(REPO + 'known/s0083_c1_ccd4.json')):
        if o['V'] > vmax or 'track' not in o or len(o['track']) < 4: continue
        a = np.array(o['track']); s = CubicSpline(a[:, 0], a[:, 1:])(t); r = rad + max(0, 16 - o['V'])
        for k in np.where((t > a[0, 0] - .05) & (t < a[-1, 0] + .05) & (s[:, 0] > X0 - 9) & (s[:, 0] < X1 + 9) & (s[:, 1] > Y0 - 9) & (s[:, 1] < Y1 + 9))[0]: m[k] |= np.hypot(u - s[k, 0], v - s[k, 1]) < r
    return m


def run():
    from search import prf
    z = np.load(D + 'cube.npz'); c, t = z['c'], z['t']; A = prf.model(83, 1, 4, 1540, 144); p, _ = peak(); Q = paths3(t); cc, K = kern(Q, t, A); R = {}
    d, var = clean(c); print('noise e/s per pixel, middle', np.median(np.sqrt(var)).round(3)); N, G = sums(d, var, cc, K)
    T = len(t); I = np.arange(T); hr = I % 2; H = {'all': slice(None), 'first half': I < T // 2, 'second half': I >= T // 2, 'odd hours': hr == 1, 'even hours': hr == 0}; H.update({f'part {k+1}/8': (I * 8 // T) == k for k in range(8)})
    R['plain'] = [summary(N, G, s, tag=k) for k, s in H.items()]
    m = ast_mask(t); v2 = np.where(m, 1e12, var); print('asteroid mask share', m.mean().round(3)); N2, G2 = sums(d, v2, cc, K); R['asteroids V<20 masked'] = [summary(N2, G2, s, tag=k) for k, s in H.items()]
    b = np.arange(T)[::-1]; cr, Kr = kern([q[::-1] for q in Q], t, A); R['same path run backwards'] = [summary(*sums(d, var, cr, Kr), tag='all')]
    for k, v in R.items(): print('==', k); [print('  ', q) for q in v]
    np.savez(D + 'sums.npz', N=N, G=G, N2=N2, G2=G2, t=t); np.savez(D + 'clean.npz', d=d, var=v2.astype('f4')); json.dump(R, open(D + 'run.json', 'w'))
    for npc in (2, 10): a, b = clean(c, npc); print(npc, 'low-rank parts:', summary(*sums(a, b, cc, K), tag='all'), flush=True)


def bodies():
    """Item 3 and 4: movers seen from TESS against P1's path."""
    from scipy.interpolate import CubicSpline
    t = np.arange(3559.5, 3584.4, .5); P = path(t); w = wcs(); L = json.load(open(REPO + 'known/s0083_c1_ccd4.json')); out = {}
    v = lambda q: np.polyfit(t - 3571.9, q, 1)[0]
    print('P1 velocity', v(P).round(2), 'bend rms px', np.std(P - np.polyval(np.polyfit(t - 3571.9, P[:, 0], 1), t - 3571.9)[:, None], 0)[0].round(2))
    # camera frame: use the CCD WCS tangent plane only for motion; far bodies are compared in degrees on the sky
    ps = w.all_pix2world(P, 0); cr = json.load(open(D + 'midhdr.json')); print('camera RA_NOM DEC_NOM ROLL', cr['RA_NOM'], cr['DEC_NOM'], cr['ROLL_NOM'])
    # camera axis = the corner of this CCD that lies about 36 deg from the spacecraft axis; local pixel axes from the WCS there
    from astropy.coordinates import SkyCoord
    bs = SkyCoord(cr['RA_NOM'], cr['DEC_NOM'], unit='deg'); co = np.array([[-20, -20], [2068, -20], [-20, 2068], [2068, 2068.]]); cs = SkyCoord(*w.all_pix2world(co, 0).T, unit='deg'); dd = bs.separation(cs).deg; j = np.argmin(abs(dd - 36)); print('corner distances from spacecraft axis', dd.round(1), 'camera axis at pixel', co[j], cs[j].to_string())
    r0, d0 = cs[j].ra.deg, cs[j].dec.deg; g1 = lambda q: np.array([(w.all_pix2world([q], 0)[0][0] - r0 + 180) % 360 - 180, w.all_pix2world([q], 0)[0][1] - d0]) * [np.cos(np.radians(d0)), 1]
    cd = np.stack([(g1(co[j] + [10, 0]) - g1(co[j] - [10, 0])) / 20, (g1(co[j] + [0, 10]) - g1(co[j] - [0, 10])) / 20], 1); inv = np.linalg.inv(cd); cr['RA_NOM'], cr['DEC_NOM'] = r0, d0
    def sky(ra, de, r0, d0):      # tangent plane at the camera centre, turned into pixel axes of this CCD
        a, d, a0, d0 = map(np.radians, (ra, de, r0, d0)); z = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(a - a0)
        return (inv @ np.degrees([np.cos(d) * np.sin(a - a0) / z, (np.sin(d) * np.cos(d0) - np.cos(d) * np.sin(d0) * np.cos(a - a0)) / z])).T, z
    p1 = sky(ps[:, 0], ps[:, 1], cr['RA_NOM'], cr['DEC_NOM'])[0]; q1 = p1 - p1.mean(0)
    for nm, cmd in (('Mars', 499), ('Jupiter', 599), ('Saturn', 699), ('Titan', 606), ('Uranus', 799), ('Neptune', 899), ('Moon', 301), ('Earth', 399), ('Ceres', '1;'), ('Vesta', '4;'), ('Pallas', '2;'), ('Juno', '3;'), ('Melpomene', '18;')):
        q = dict(format='text', COMMAND=f"'{cmd}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'", START_TIME="'2024-09-06 00:00'", STOP_TIME="'2024-09-30 12:00'", STEP_SIZE="'12h'", QUANTITIES="'1,9'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'")
        r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60).text
        if '$$SOE' not in r: print(nm, 'no answer', r[-200:]); continue
        e = np.array([[float(g) if g.strip() not in ('', 'n.a.') else np.nan for g in l.split(',')[3:6]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]); x, zz = sky(e[:, 0], e[:, 1], cr['RA_NOM'], cr['DEC_NOM']); tt = 3559.5 + np.arange(len(e)) * .5
        sep = np.degrees(np.arccos(zz)); k = np.minimum(len(tt), len(t)); vx = np.polyfit(tt[:k] - 3571.9, x[:k], 1)[0]
        g = x[:k] - x[:k].mean(0); a = q1[:k]; a = a - a.mean(0); same = np.sqrt(((g - a)**2).sum(1).mean()); opp = np.sqrt(((g + a)**2).sum(1).mean()); mx = np.sqrt(((g * [-1, 1] - a)**2).sum(1).mean()); my = np.sqrt(((g * [1, -1] - a)**2).sum(1).mean())
        if np.nanmin(sep) > 45: print(nm, 'over 45 deg from the camera axis'); continue
        print(f'{nm:9s} at camera px {x[len(x)//2].round()} RA {e[len(e)//2,0]:.2f} Dec {e[len(e)//2,1]:.2f} V {np.nanmean(e[:,2]):.1f} from camera centre {np.nanmin(sep):.1f}-{np.nanmax(sep):.1f} deg; px/day in this CCD frame {vx[0]:.2f} {vx[1]:.2f}; rms from P1 path (free offset) same {same:.1f} opposite {opp:.1f} mirror-x {mx:.1f} mirror-y {my:.1f}')
    # other output slices: 0-511, 512-1023, 1024-1535, 1536-2047
    S = {}
    for o in L:
        if len(o.get('track', [])) < 4: continue
        a = np.array(o['track']); S[o['name']] = (o['V'], a, CubicSpline(a[:, 0], a[:, 1:]))
    no = [o for o in L if o['name'] not in S]; tt = np.arange(3559.5, 3584.4, 1 / 24); PP = path(tt); hh = [(o['name'], o['V'], int((np.hypot(o['x'] + o['vx'] * (tt - o['btjd_mid']) - PP[:, 0], o['y'] + o['vy'] * (tt - o['btjd_mid']) - PP[:, 1]) < 2).sum())) for o in no]; hh = [h for h in hh if h[2]]
    print('no track in the list:', len(no), 'V range', min(o['V'] for o in no), 'slowest', min(o['rate_px_day'] for o in no), '; straight-line crossings within 2 px:', len(hh), 'V<21:', sum(h[1] < 21 for h in hh), 'hours', sum(h[2] for h in hh), hh)
    print('asteroids with track', len(S)); hits = []; cross = []
    tf = np.arange(3559.45, 3584.38, 1 / 24); F = path(tf)
    maps = {}
    for sl in range(4):
        for ps_ in range(4):                    # column places in slice sl equal to those of P1 in its own slice, same or opposite read direction
            col = F[:, 0] - 512 * ps_; ok = (col >= 0) & (col < 512)
            if sl != ps_: maps[f'slice {ps_}->{sl} shifted'] = (np.where(ok, col + 512 * sl, np.nan), F[:, 1]); maps[f'slice {ps_}->{sl} mirrored'] = (np.where(ok, 511 - col + 512 * sl, np.nan), F[:, 1])
    maps['mirror about column 1535.5'] = (3071 - F[:, 0], F[:, 1]); maps['whole CCD mirrored'] = (2047 - F[:, 0], F[:, 1])
    for n, (V, a, s) in S.items():
        on = (tf > a[0, 0]) & (tf < a[-1, 0]); q = s(tf)
        if V < 15:
            for k, (X, Y) in maps.items():
                e = np.hypot(q[:, 0] - X, q[:, 1] - Y); g = on & (e < 3); hits.append((n, V, k, int(g.sum()), round(float(np.nanmin(np.where(on, e, 9e9))), 1)))
            e = abs(q[:, 1] - F[:, 1]); hits.append((n, V, 'same row, any column', int((on & (e < 3)).sum()), round(float(e[on].min()), 1)))
        e = np.hypot(*(q - F).T); g = on & (e < 2)
        if g.any(): k = np.argmin(np.where(on, e, 99)); cross.append((round(float(tf[k]), 2), n, V, round(float(e[k]), 2), int(g.sum())))
    print('V<15, hours within 3 px of a shifted or mirrored P1 path (only >0 or nearest < 20):'); [print('  ', h) for h in hits if h[3] > 0 or h[4] < 20]
    cross.sort(); print('asteroids within 2 px of P1:', len(cross), 'V<20:', sum(h[2] < 20 for h in cross), 'V<21:', sum(h[2] < 21 for h in cross)); [print('  BTJD %.2f %s V %.1f nearest %.2f px, %d h' % h) for h in cross if h[2] < 22]
    f = sum(10**(-.4 * (h[2] - 21.3)) * h[4] for h in cross) / len(tf); print('all these together give mean light as V', round(21.3 - 2.5 * np.log10(max(f, 1e-9)), 2), '; hours with any:', sum(h[4] for h in cross), 'of', len(tf)); json.dump(cross, open(D + 'cross.json', 'w'))


def fine(d, var, Q, t, A, g):
    """Per bin numerator and weight at sub-pixel offsets g x g (dy, dx)."""
    T = len(t); N = np.zeros((T, len(g), len(g))); G = N.copy(); v, u = np.mgrid[-5:6, -5:6]
    for a, dy in enumerate(g):
        for b, dx in enumerate(g):
            c, K = kern([q + [dx, dy] for q in Q], t, A); y = c[:, 1, None, None] - Y0 + v; x = c[:, 0, None, None] - X0 + u; k = np.arange(T)[:, None, None]
            D_, W = d[k, y, x], 1 / var[k, y, x]; N[:, a, b] = (D_ * W * K).sum((1, 2)); G[:, a, b] = (W * K * K).sum((1, 2))
    return N, G


def where_(N, G, g, sel, noise):
    """Best offset and 1 sigma errors from a parabola through S/N squared; noise = scatter of random paths in units of the formal error."""
    q = np.maximum(N[sel].sum(0), 0)**2 / G[sel].sum(0) / noise**2; j = np.array(np.unravel_index(np.argmax(q), q.shape)); v, u = np.meshgrid(g, g, indexing='ij'); m = np.hypot(v - g[j[0]], u - g[j[1]]) < .65
    M = np.stack([np.ones(m.sum()), u[m], v[m], u[m]**2, u[m] * v[m], v[m]**2], 1); a = np.linalg.lstsq(M, q[m], rcond=None)[0]; Hh = np.array([[2 * a[3], a[4]], [a[4], 2 * a[5]]]); o = -np.linalg.solve(Hh, a[1:3]); C = np.linalg.inv(-Hh / 2)
    return o, np.sqrt(np.maximum(np.diag(C), 0)), float(np.sqrt(q.max()))


def aper(d, iv, Q, t, sel, R=(1, 2, 3)):
    """Light inside R pixels: pixels averaged on a 0.5 px grid round the path with weights 1/variance, then summed over the circle."""
    c = np.rint(Q[1]).astype(int); v, u = np.mgrid[-5:6, -5:6]; k = np.arange(len(t))[:, None, None]; y, x = c[:, 1, None, None] - Y0 + v, c[:, 0, None, None] - X0 + u; D_, W = d[k, y, x][sel], iv[k, y, x][sel]; f = (Q[1] - c)[sel]
    a = np.floor((u - f[:, 0, None, None]) * 2 + 10).astype(int); b = np.floor((v - f[:, 1, None, None]) * 2 + 10).astype(int); g = (a >= 0) & (a < 20) & (b >= 0) & (b < 20); j = (b * 20 + a)[g]
    s = np.bincount(j, (D_ * W)[g], 400) / np.maximum(np.bincount(j, W[g], 400), 1e-9); q = (np.arange(20) - 9.5) / 2; r = np.hypot(q[None], q[:, None]).ravel(); return np.array([s[r < x].mean() * np.pi * x * x for x in R])


def width():
    from search import prf; from scipy.ndimage import gaussian_filter
    z = np.load(D + 'clean.npz'); d, var = z['d'], z['var']; c = np.load(D + 'cube.npz'); t, c = c['t'], c['c']; A = prf.model(83, 1, 4, 1540, 144); T = len(t); al = np.ones(T, bool); iv = 1 / var; Q = [q + [-.12, -.04] for q in paths3(t)]
    offs = [(-18, 0), (18, 0), (0, 14), (0, -13), (-17, 13), (17, -12)]; ro = [(x, y) for x in range(-24, 25, 4) for y in range(-14, 15, 4) if np.hypot(x, y) > 6.5]; L = [('point', 0), ('FWHM 1 px', 1), ('FWHM 2 px', 2), ('FWHM 3 px', 3), ('FWHM 4 px', 4)]
    AA = [(lambda a: a / a.sum() * 81)(gaussian_filter(A, w / 2.355 * 9) if w else A) for _, w in L]; k = np.arange(T)[:, None, None]; mv, mu = np.mgrid[-6:7, -6:7]
    def fits_(dd, QQ):                                     # weighted fit of each source shape at one place: light, squared S/N
        o = []
        for a in AA: cc, K = kern(QQ, t, a, 6); y, x = cc[:, 1, None, None] - Y0 + mv, cc[:, 0, None, None] - X0 + mu; n, g = (dd[k, y, x] * iv[k, y, x] * K).sum(), (iv[k, y, x] * K * K).sum(); o.append((n / g, n / g**.5))
        return np.array(o)
    mine = aper(d, iv, Q, t, al); rn = np.array([aper(d, iv, [q + o for q in Q], t, al) for o in ro]); print('P1 light in 1, 2, 3 px', mine.round(3), 'other paths mean', rn.mean(0).round(3), 'scatter', rn.std(0).round(3), len(ro), 'paths', flush=True)
    F0 = fits_(d, Q); rf = np.array([fits_(d, [q + o for q in Q])[:, 1] for o in ro[::2]]); sn = rf.std(0); C = np.cov(rn.T)
    for (n, w), f, s in zip(L, F0, sn): print(f'fit {n}: light {f[0]:.2f} e/s, S/N formal {f[1]:.1f}, over scatter {f[1]/s:.1f}', flush=True)
    for (n, w), a in list(zip(L, AA))[:4]:
        ci = c.copy()
        for o in offs: cc, K = kern([q + o for q in Q], t, a, 6); np.add.at(ci, (k, cc[:, 1, None, None] - Y0 + mv, cc[:, 0, None, None] - X0 + mu), K.astype('f4'))
        di = clean(ci)[0] - d; ap = np.array([aper(di, iv, [q + o for q in Q], t, al) for o in offs]); m = ap.mean(0); Ci = np.linalg.inv(C); f = mine @ Ci @ m / (m @ Ci @ m); r = mine - f * m; ff = np.array([fits_(di, [q + o for q in Q])[:, 1] for o in offs]).mean(0)
        print(f'injected {n}, 1 e/s: light in 1,2,3 px {m.round(3)} spread {ap.std(0).round(3)}, ratios {(m[1:]/m[0]).round(2)}; P1 total light {f:.2f} e/s, Tmag {20.44-2.5*np.log10(f):.2f}, V {21.09-2.5*np.log10(f):.2f}, chi2 {r @ Ci @ r:.1f} for 2; S/N of the five fitted shapes over that of the point fit {(ff/ff[0]).round(2)}', flush=True)
    print('P1: ratios', (mine[1:] / mine[0]).round(2), 'S/N of the five shapes over that of the point fit', (F0[:, 1] / F0[0, 1]).round(2))


def refine():
    from search import prf
    z = np.load(D + 'clean.npz'); d, var = z['d'], z['var']; cz = np.load(D + 'cube.npz'); t = cz['t']; A = prf.model(83, 1, 4, 1540, 144); Q = paths3(t); g = np.arange(-1.5, 1.51, .25); T = len(t); I = np.arange(T); R = json.load(open(D + 'run.json')); ns = R['plain'][0]['noise']; w = wcs()
    N, G = fine(d, var, Q, t, A, g); np.savez(D + 'fine.npz', N=N, G=G, g=g); pos = []; print('noise factor', ns)
    for n in (1, 3, 8):
        for k in range(n):
            sel = (I * n // T) == k; o, e, s = where_(N, G, g, sel, ns); tm = t[sel].mean(); P = path(np.array([tm]))[0]; r0 = w.all_pix2world([P], 0)[0]; r1 = w.all_pix2world([P + o], 0)[0]
            da = (r1 - r0) * 3600 * [np.cos(np.radians(r0[1])), 1]; print(f'{n}:{k+1} BTJD {tm:.2f} offset px {o.round(2)} +- {e.round(2)} S/N {s:.1f}; RA {r1[0]:.5f} Dec {r1[1]:.5f}; from the track {da.round(1)} arcsec +- {20.6*e.mean():.1f}'); pos.append((n, k, tm, *o, *e, s, *r1, *da))
    p8 = np.array([q for q in pos if q[0] == 8]); u = p8[:, 2] - 3571.9
    for a, nm in ((3, 'x'), (4, 'y')):
        f, cv = np.polyfit(u, p8[:, a], 1, w=1 / p8[:, a + 2], cov='unscaled'); r = (p8[:, a] - np.polyval(f, u)) / p8[:, a + 2]; J = np.array([[-12.5, 1], [12.5, 1]]); er = np.sqrt(np.diag(J @ cv @ J.T))
        print(nm, f'line through 8 offsets: slope {f[0]:.3f} +- {cv[0, 0]**.5:.3f} px/day; at start and end {(J @ f).round(2)} +- {er.round(2)} px; chi2 {(r**2).sum():.1f} for 6')
    np.savez(D + 'pos.npz', p8=p8)


def trims():
    """Does the light depend on a few hours? And is it steady?"""
    z = np.load(D + 'sums.npz'); N, G = z['N2'], z['G2']; B = 26; s = N[:, B, B] / np.sqrt(np.maximum(G[:, B, B], 1e-9)); o = np.argsort(s); T = len(s); print('best hours', [(round(float(z['t'][i]), 2), round(float(s[i]), 1)) for i in o[::-1][:5]])
    for f in (.02, .05, .1): k = np.ones(T, bool); n = int(f * T); k[o[:n]] = k[o[-n:]] = False; print(f'without the {n} best and {n} worst hours', summary(N, G, k))
    print('share of hours above zero', (s > 0).mean().round(3))
    z_, f, g = score(N, G); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; I = np.arange(T) * 8 // T; fg, a = plt.subplots(2, 5, figsize=(12, 5.2)); a = a.ravel()
    for i, ax in enumerate(a[:9]):
        m = z_ if i == 0 else score(N, G, I == i - 1)[0]; ax.imshow(m, origin='lower', extent=(-26.5, 26.5, -26.5, 26.5), cmap='gray', vmin=-4, vmax=8 if i else 14); ax.set_title('whole sector' if i == 0 else f'part {i} of 8', fontsize=9); ax.set_xlabel('px from path', fontsize=7); ax.tick_params(labelsize=7)
    a[9].plot(z['t'], np.cumsum(N[:, B, B]) / np.sqrt(G[:, B, B].sum()), color='#2a6fbb'); a[9].set_title('running S/N (formal)', fontsize=9); a[9].set_xlabel('BTJD', fontsize=7); a[9].tick_params(labelsize=7); plt.tight_layout(); plt.savefig(REPO + 'survey-p/follow/P1/tess_check.png', dpi=80)


def saturn():
    """Is P1's path a copy of Saturn's path, shifted, turned and scaled? Compared with the orbit path and the eight measured places."""
    p8 = np.load(D + 'pos.npz')['p8']; w = wcs(); t = p8[:, 2]; P = path(t); M = P + p8[:, 3:5]; e = p8[:, 5:7]
    from astropy.time import Time
    q = dict(format='text', COMMAND="'699'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@-95'", START_TIME="'JD2460558.5'", STOP_TIME="'JD2460585.5'", STEP_SIZE="'6h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_CORR="'LT'")
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60).text; a = np.array([[float(l.split(',')[k]) for k in (0, 2, 3, 4)] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
    from scipy.interpolate import CubicSpline
    X = CubicSpline(a[:, 0] - 2457000, a[:, 1:])(t); print('Saturn distance from TESS au', np.linalg.norm(X, axis=1)[[0, 4, 7]].round(2)); ax = np.radians([347.83, 15.8237]); n = np.array([np.cos(ax[1]) * np.cos(ax[0]), np.cos(ax[1]) * np.sin(ax[0]), np.sin(ax[1])]); ea = np.array([-np.sin(ax[0]), np.cos(ax[0]), 0]); no = np.cross(n, ea); z = X @ n; g = np.stack([X @ ea / z, X @ no / z], 1)
    c0 = np.array([-20, 2068.]); h = np.radians(w.all_pix2world([c0 + [10, 0], c0 - [10, 0], c0 + [0, 10], c0 - [0, 10]], 0)); J = np.stack([(h[0] - h[1]) / 20, (h[2] - h[3]) / 20], 1) * np.array([[np.cos(ax[1])], [1]]); S_ = (np.linalg.inv(J) @ g.T).T
    y = M.ravel(); W = 1 / e.ravel()
    for nm, hand in (('turned and scaled', 1), ('mirrored, turned and scaled', -1), ('shifted only', 0)):
        A = [];
        for sx, sy in S_ - S_.mean(0):
            if hand == 0: A += [[1, 0], [0, 1]]
            else: A += [[sx, -sy * hand, 1, 0], [sy, sx * hand, 0, 1]] if hand == 1 else [[sx, sy, 1, 0], [-sy, sx, 0, 1]]
        A = np.array(A, float); yy = y - (S_ - S_.mean(0)).ravel() if hand == 0 else y; s = np.linalg.lstsq(A * W[:, None], yy * W, rcond=None)[0]; r = (yy - A @ s) * W; print(f'Saturn path {nm}: chi2 {(r**2).sum():.1f} for {len(y)-A.shape[1]}, rms px {np.std(yy - A @ s):.2f}', '' if hand == 0 else f'scale {np.hypot(*s[:2]):.3f} turn {np.degrees(np.arctan2(s[1], s[0])):.1f} deg')
    r = ((M - P) / e); print('search orbit, no free number: chi2', (r**2).sum().round(1), 'for 16 (5 orbit numbers were fitted by the search)')


def ground():
    """P1's sky place from Earth on the three Mt Lemmon nights, from the search orbit, for places.json."""
    from search import geom; from scipy.interpolate import CubicSpline; from astropy.time import Time; from astropy.coordinates import get_body_barycentric as gb
    p, tref = peak(); A = np.load(REPO + 'data/obs_-95_3558.5_3585.4.npy'); obs = CubicSpline(A[:, 0] - 2457000, A[:, 1:]); T = geom.Tile(wcs(), p['tx'] + 128, p['ty'] + 128, np.array([tref]), obs, tref); L = json.load(open(REPO + 'survey-p/follow/P1/places.json'))['places']
    for l in L[1:4]:
        tt = Time(l['utc'].replace(' ', 'T'), scale='utc').tdb; bt = tt.jd - 2457000
        def place(tb, O): # direction at the tile centre, then moved to P1 by the path itself: solve the object's position along TESS's line of sight
            P0 = T.R0 + p['delta'] * T.n; r = np.linalg.norm(P0); dt = tb - tref; dist = (P0 - .5 * geom.GM * P0 / r**3 * dt**2 - obs(tb)) @ T.n
            s = np.radians(wcs().all_pix2world(path(np.array([tb])), 0)[0]); d = np.array([np.cos(s[1]) * np.cos(s[0]), np.cos(s[1]) * np.sin(s[0]), np.sin(s[1])]); return obs(tb) + d * dist / (d @ T.n) - O, dist
        q = json.load(open(D + 'midhdr.json')); lt = float(obs(bt) @ T.n) * 499.005 / 86400; E = (gb('earth', tt) - gb('sun', tt)).xyz.to_value('au')
        for lab, tb in (('path times taken as BTJD barycentric', bt + lt), ('as TESS clock', bt)):
            if tb > 3584.4: continue
            v, dist = place(tb, E); v = v / np.linalg.norm(v); ra, de = np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2])); print(l['utc'], lab, 'TESS-Earth au', np.linalg.norm(obs(bt) - E).round(5), f'RA {ra:.5f} Dec {de:.5f}; minus places.json', (((ra - l['ra'] + 180) % 360 - 180) * 3600 * np.cos(np.radians(de))).round(1), ((de - l['dec']) * 3600).round(1), 'arcsec')


if __name__ == '__main__' and len(sys.argv) > 1: [globals()[a]() for a in sys.argv[1:]]
