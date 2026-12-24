"""Rules 12c and 13. Frozen before any pixel of the archive files was read.
python j12.py july|may|sim  DIR_WITH_FILES      sim = raw frames faked from two May r frames that were already seen."""
import ap; ap.MK = (1., 1.25)
from mf import *
import hashlib
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter, median_filter
from astropy.time import Time
mode, DIR = sys.argv[1], Path(sys.argv[2]); W = 3.; NC = 2000; A0 = .27; OV = (56, 50)      # data start of a raw DECam chip (0-based x, y), 2048 x 4096
C1 = pickle.load(open(SC / 'orbit_g3.pkl', 'rb'))[1]; C2 = pickle.load(open(SC / 'orbit_L1.pkl', 'rb'))[1]
JULY = [dict(f='c4d_180713_004947_ori_hdu35.fits.fz', ccd=2, open='2018-07-13T00:49:47.891', exp=30., b='r', raw=1), dict(f='c4d_180713_005044_ori_hdu34.fits.fz', ccd=1, open='2018-07-13T00:50:44.721', exp=30., b='r', raw=1)]
MAY = [dict(f=f'c4d_180523_{k}_ooi_hdu56.fits.fz', open=t, exp=78., b='i', raw=0) for k, t in (('045310', '2018-05-23T04:53:10.776'), ('045458', '2018-05-23T04:54:58.160'), ('045645', '2018-05-23T04:56:45.742'))]
SIM = [dict(f=f'sim{k}.fits', ccd=k, open=None, mjd=m, exp=63., b='r', raw=1) for k, m in ((1, 58261.20768), (2, 58261.20874))]
FR = dict(july=JULY, may=MAY, sim=SIM)[mode]
for r in FR: r['mjd'] = r.get('mjd') or Time(r['open']).mjd + r['exp'] / 172800


def hdu(p):
    h = [x for x in fits.open(p) if x.header.get('NAXIS', 0) == 2 or x.header.get('ZNAXIS', 0) == 2][-1]; return np.array(h.data, float), h.header


def put(p, shape):
    """Calibration frame on the raw pixel grid. Its size gives the trimmed edge, equal on all sides."""
    a, _ = hdu(p); e = (2048 - a.shape[1]) // 2; o = np.full(shape, np.nan); o[OV[1] + e:OV[1] + e + a.shape[0], OV[0] + e:OV[0] + e + a.shape[1]] = a; return o


def reduce_raw(r):
    a, h = hdu(DIR / r['f']); s = a.shape; assert s == (4146, 2160), s; k = r['ccd']; cal = lambda n: put(DIR / n, s); o = np.full(s, np.nan)
    for x0, x1, b0, b1 in ((56, 1080, 6, 56), (1080, 2104, 2104, 2154)): v = np.median(a[:, b0 + 5:b1 - 5], 1); o[50:, x0:x1] = a[50:, x0:x1] - median_filter(v, 51)[50:, None]
    if mode != 'sim': o -= cal(f'c4d_180713_193404_zci_v1_ccd{k}.fits.fz'); fl = cal(f'c4d_180713_200242_fci_r_v1_ccd{k}.fits.fz'); o = np.where((fl > .3 * np.nanmedian(fl)), o / fl, np.nan)
    m = lambda x0, x1: np.nanmedian(o[300:3900, x0:x1]); o[:, 1080:] *= m(1000, 1075) / m(1085, 1160)                 # amplifier B to the sky of A
    if mode != 'sim':
        il = cal(f'c4d_180713_041303_ici_r_v1_ccd{k}.fits.fz'); il /= np.nanmedian(il); q = np.where(il > .3, o / il, np.nan); rough = lambda z: np.nanstd([np.nanmedian(z[y:y + 256, x:x + 256]) for y in range(60, 3800, 256) for x in range(70, 1830, 256)]) / np.nanmedian(z)
        print('  sky roughness without, with illumination frame', round(rough(o), 4), round(rough(q), 4)); o = q if rough(q) < rough(o) else o
    return np.nan_to_num(o), h


class Tied:
    """Header solution plus a linear correction to DR10 stars."""
    def __init__(s, a, h, ra, de, b):
        w = WCS(h); s.w = w; s.pixel_scale_matrix = w.pixel_scale_matrix; T = cat(ra, de); f_ = T[:, 2 + 'griz'.index(b)]; k = (f_ > 4) & (f_ < 300) & (T[:, 6] > 0); T = T[k]; bx, by = w.all_world2pix(T[:, 0], T[:, 1], 0); g = gaussian_filter(a - np.median(a[a != 0]), 2.); sd = 1.48 * np.median(np.abs(g[a != 0])); yy, xx = np.where((g == maximum_filter(g, 11)) & (g > 12 * sd)); dx = (xx[:, None] - bx[None]).ravel(); dy = (yy[:, None] - by[None]).ravel(); q = (np.abs(dx) < 400) & (np.abs(dy) < 400); hh, ex, ey = np.histogram2d(dx[q], dy[q], bins=267, range=((-400, 400),) * 2); i, j = np.unravel_index(hh.argmax(), hh.shape); P = np.c_[bx + ex[i] + 1.5, by + ey[j] + 1.5]; tr = cKDTree(np.c_[xx, yy])
        for it in range(4):
            d, n = tr.query(P); m = d < (6 if it == 0 else 3); src = np.c_[np.ones(m.sum()), bx[m], by[m]]; cxy = []
            for u, v in np.c_[xx, yy][n[m]]:
                z = np.clip(g[max(0, v - 4):v + 5, max(0, u - 4):u + 5], 0, None); Y_, X_ = np.indices(z.shape); cxy.append((u - 4 + (z * X_).sum() / z.sum(), v - 4 + (z * Y_).sum() / z.sum()) if z.shape == (9, 9) else (u, v))
            cxy = np.array(cxy); s.co = np.linalg.lstsq(src, cxy, rcond=None)[0]; P = np.c_[np.ones(len(bx)), bx, by] @ s.co
        s.n = int(m.sum()); s.rms = 1.48 * np.median(np.abs(cxy - src @ s.co), 0) * .263; s.votes = int(hh.max()), int(np.sort(hh.ravel())[-20])
    def all_world2pix(s, r, d, o): x, y = s.w.all_world2pix(r, d, o); q = np.stack([np.ones_like(x), x, y], -1) @ s.co; return q[..., 0], q[..., 1]


def clouds(mjd):
    lo, hi = -360, 20; return [f.Cloud(S, 1200, lo, hi, h=4.) for S in (C1, C2)]
CL = clouds(None); M = []; valid = True
MANI = {q.get('file'): q.get('sha256') for q in json.load(open(DIR / 'manifest.json'))} if (DIR / 'manifest.json').exists() else {}
for r in FR:
    if r['f'] in MANI: assert hashlib.sha256((DIR / r['f']).read_bytes()).hexdigest() == MANI[r['f']], 'checksum ' + r['f']
    ra, de, _, _ = CL[0].middle(r['mjd'], 'decam'); a, h = reduce_raw(r) if r['raw'] else hdu(DIR / r['f']); t = Tied(a, h, ra, de, r['b']); F = Frame([(a, t)], ra, de, r['b']); ex = 10**(-.4 * (EXP[r['b']] - 22.5)); A = amp(F, W, ex); q = (np.abs(F.X) < 110) & (np.abs(F.Y) < 110) & np.isfinite(A); md = np.median(A[q]); s = 1.48 * np.median(np.abs(A[q] - md)); ok = t.n >= 20 and t.rms.max() < .3 and F.nz >= 10; valid &= ok
    M.append(dict(r=r, F=F, A=A - md, md=md, s=s, ex=ex, ra=ra, de=de, EN=[f.offsets(c.at(r['mjd'], 'decam'), ra, de) for c in CL])); print(r['f'], 'mjd', round(r['mjd'], 6), 'stars tied', t.n, 'rms arcsec', t.rms.round(2), 'votes', t.votes, 'zero point stars', F.nz, 'sky', round(float(F.sb), 2), 'sigma of A', round(float(s), 3), 'valid', ok, flush=True)
s0 = 1 / np.sqrt(sum(1 / m['s']**2 for m in M)); J = [(a, b) for a in np.arange(-1.6, 1.7, .8) for b in np.arange(-1.6, 1.7, .8)] if mode != 'may' else [(a, b) for a in np.arange(-.8, .9, .4) for b in np.arange(-.8, .9, .4)]
print('expected S/N at A 0.27:', round(A0 / s0, 1), '-> depth', 'counts' if A0 / s0 >= 4 else 'does NOT count')


def best(ox, oy, c, maps=None):
    o = (-9,)
    for a, b in J:
        num = den = 0; per = []
        for i_, m in enumerate(M):
            A = m['A'] if maps is None else maps[i_]; E, N = m['EN'][c]; i = np.clip(np.rint((E + ox + a + HALF) / PX).astype(int), 0, A.shape[1] - 1); j = np.clip(np.rint((N + oy + b + HALF) / PX).astype(int), 0, A.shape[0] - 1); v = A[j, i]; g = np.isfinite(v); num = num + np.where(g, v, 0) / m['s']**2; den = den + g / m['s']**2; per.append(v)
        z = np.where(den > .5 / s0**2, num / np.sqrt(np.maximum(den, 1e-9)), -9); k = z.argmax()
        if z[k] > o[0]: o = (z[k], num[k] / den[k], 1 / np.sqrt(den[k]), k, a, b, [float(p[k]) for p in per])
    return o


for c, nm in enumerate(('reading 1, orbit named in rule 12', 'reading 2, orbit without the February places')):
    rng = np.random.default_rng(6); q = []; t = 0
    while len(q) < NC and t < 4 * NC:
        t += 1; a, b = rng.uniform(20, 80), rng.uniform(0, 2 * np.pi); z = best(a * np.cos(b), a * np.sin(b), c)[0]
        if z > -8: q.append(z)
    q = np.array(q); lim = np.percentile(q, 99); rec = []                                                                # injections into the calibrated pixels, before masking and matched filter
    for _ in range(60 if mode != 'sim' else 10):
        while True:
            a, b = rng.uniform(20, 80), rng.uniform(0, 2 * np.pi); ox, oy = a * np.cos(b), a * np.sin(b); E, N = M[0]['EN'][c]; k0 = rng.integers(len(E))
            if best(ox, oy, c)[0] > -8: break
        mp = []
        for m in M: F = m['F']; E, N = m['EN'][c]; sg = W / 2.355; P = np.exp(-((F.X - E[k0] - ox)**2 + (F.Y - N[k0] - oy)**2) / 2 / sg**2) / (2 * np.pi * sg**2) * A0 * m['ex']; V = F.V; F.V = V + P; mp.append(amp(F, W, m['ex']) - m['md']); F.V = V
        rec.append(best(ox, oy, c, mp)[0] > lim)
    v = best(0, 0, c); p = (1 + (q >= v[0]).sum()) / (1 + len(q)); print(nm, '| S/N', round(float(v[0]), 1), '| copies', len(q), 'median', np.median(q).round(1), '99%', lim.round(1), '| p', round(float(p), 4), '| injected at A 0.27 found', f'{np.mean(rec):.2f}', '| calibration valid', valid)
    if v[0] < -8: print('   place masked: no decision'); continue
    m0 = M[0]; k, a, b = v[3:6]; E, N = m0['EN'][c]; e, n = E[k] + a, N[k] + b; ra, de = m0['ra'] + e / 3600 / np.cos(np.radians(m0['de'])), m0['de'] + n / 3600; print('   A', round(float(v[1]), 2), '+-', round(float(v[2]), 2), 'per frame', [(round(x, 2), round(float(m['s']), 2)) for x, m in zip(v[6], M)], 'place in frame 1', round(float(ra), 5), round(float(de), 5), 'from region centre', round(float(e), 1), round(float(n), 1), flush=True)
pickle.dump([dict(r=m['r'], A=m['A'], s=m['s'], ra=m['ra'], de=m['de']) for m in M], open(SC / f'j12_{mode}.pkl', 'wb'))
