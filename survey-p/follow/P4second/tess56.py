"""P4, second program, TESS Sector 56 camera 1 CCD 3. Own reader (HTTP Range on the public MAST cube) and own stack. Rule: rule.md."""
import sys, json, time, numpy as np, requests
from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[3])]; D = Path('/home/user/p1data'); URL = 'https://stpubdata.s3.amazonaws.com/tess/public/mast/tess-s0056-1-3-cube.fits'
X0, X1, R0, R1 = 1880, 2048, 1690, 1791; Q = np.load(D / 't56.npz'); S = requests.Session(); H = json.load(open(D / 'h56.json')); tm = (Q['t0'] + Q['t1']) / 2


def wcs():
    from astropy.io import fits; from astropy.wcs import WCS
    h = fits.Header()
    for k, v in H.items():
        if k.split('_')[0] in ('A', 'B', 'AP', 'BP', 'CTYPE1', 'CTYPE2', 'CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'CD1', 'CD2', 'RADESYS', 'WCSAXES') and k not in ('A_DMAX', 'B_DMAX'): h[k] = v
    h['CRPIX1'] -= 44; return WCS(h)


def path(t, y=None, t0=None):
    """Trimmed column and row (0-based) at BTJD t as TESS sees the orbit. Frame times are barycentric; corrected with BARYCORR."""
    import ground as g; from scipy.interpolate import CubicSpline
    f = D / 'tesspos.npy'
    if not f.exists():
        r = g.fi.get('https://ssd.jpl.nasa.gov/api/horizons.api', dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", START_TIME="'JD2459824.5'", STOP_TIME="'JD2459854.5'", STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")).text; np.save(f, [[float(l.split(',')[k]) for k in (0, 2, 3, 4)] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
    A = np.load(f); jd = np.asarray(t) + 2457000 - H['BARYCORR']; O = CubicSpline(A[:, 0], A[:, 1:])(jd); return wcs().all_world2pix(g.radec(g.Y0 if y is None else y, g.T0 if t0 is None else t0, O, jd), 0)


def show():
    t = np.arange(2825.5, 2853.2, 1.); P = path(t); print('BTJD x y'); [print(f'{a:.1f} {x:.2f} {y:.2f}') for a, (x, y) in zip(t, P)]; print('BARYCORR middle', H['BARYCORR'])


def rng_(a, b):
    for i in range(6):
        try:
            r = S.get(URL, headers={'Range': f'bytes={a}-{b - 1}'}, timeout=90)
            if r.status_code == 206 and len(r.content) == b - a: return r.content
        except requests.RequestException: pass
        time.sleep(2**i)
    raise IOError('range')


def get():
    """One read per row (columns X0..X1, all frames), reduced at once to trimmed means in 3 h bins."""
    NT, NX, off = int(Q['NT']), int(Q['NX']), int(Q['off']); use = ((Q['q'] & 191) == 0) & np.isfinite(tm) & (tm > 1000); b = np.where(use, np.floor((tm - tm[use].min()) * 8), -1).astype(int); B = [np.where(b == i)[0] for i in range(b.max() + 1)]; B = [k for k in B if len(k) >= 20]; nx = X1 - X0
    def row(y):
        a = off + ((y * NX + X0 + 44) * NT) * 8; v = np.frombuffer(rng_(a, a + nx * NT * 8), '>f4').reshape(nx, NT, 2)[..., 0].astype('f4'); o = np.empty((len(B), nx), 'f4')
        for i, k in enumerate(B): s = np.sort(v[:, k], 1); c = len(k) // 8; o[i] = s[:, c:-c].mean(1)
        return o
    with ThreadPoolExecutor(3) as ex: c = np.stack(list(ex.map(row, range(R0, R1))), 1)
    np.savez(D / 'c56.npz', c=c, t=np.array([tm[k].mean() for k in B]), n=np.array([len(k) for k in B])); print('bins', c.shape, 'BTJD', tm[B[0]].mean(), tm[B[-1]].mean(), 'nan share', np.isnan(c).mean())


def clean(c, npc=5):
    from scipy.ndimage import median_filter
    T, h, w = c.shape; med = np.median(c, 0); r = c - med; r -= np.median(r, (1, 2), keepdims=True); M = r.reshape(T, -1).copy(); sp = 1.48 * np.median(abs(M), 0) + 1e-3 * np.maximum(med.ravel(), 1) + .3
    for _ in range(3): U, s_, V = np.linalg.svd(M / sp, full_matrices=False); L = (U[:, :npc] * s_[:npc]) @ V[:npc] * sp; d = r.reshape(T, -1) - L; s = 1.48 * np.median(abs(d), 0) + .02; M = L + np.clip(d, -2.5 * s, 2.5 * s)
    d = d.reshape(T, h, w)
    for k in range(T): d[k] -= median_filter(d[k], (17, 17), mode='nearest')
    sp = 1.48 * np.median(abs(d - np.median(d, 0)), 0) + .01; d = d - np.median(d, 0); st = 1.48 * np.median(abs(d / sp), (1, 2)); st /= np.median(st); var = (sp[None] * st[:, None, None])**2; lim = 6 * np.sqrt(var); d = np.clip(d, -lim, lim); return d, np.where(sp > 4 * np.median(sp), 1e12, var)


def stack(npc=5, sel=None, tag='', c=None):
    from search import prf
    z = np.load(D / 'c56.npz'); t = z['t']; d, var = clean(z['c'] if c is None else c, npc); P0 = path(t); keep = (P0[:, 0] < 2045.5) & (np.ones(len(t), bool) if sel is None else sel(t)); t, d, var = t[keep], d[keep], var[keep]; Ps = [path(t + a) for a in (-1 / 24, 0, 1 / 24)]; A = prf.model(56, 1, 3, 2015, 1736); v, u = np.mgrid[-4:5, -4:5]; k = np.arange(len(t))[:, None, None]
    def at(dx, dy):
        c_ = np.rint(Ps[1] + [dx, dy]).astype(int); K = sum(prf.stamp(A, p[:, 0] + dx - c_[:, 0], p[:, 1] + dy - c_[:, 1], 4) for p in Ps) / 3; x, y = c_[:, 0, None, None] - X0 + u, c_[:, 1, None, None] - R0 + v; ok = (x >= 0) & (x < X1 - X0) & (y >= 0) & (y < R1 - R0); xx, yy = np.clip(x, 0, X1 - X0 - 1), np.clip(y, 0, R1 - R0 - 1); w = np.where(ok, 1 / var[k, yy, xx], 0); return (d[k, yy, xx] * w * K).sum(), (w * K * K).sum()
    near = [(a, b) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1) if np.hypot(a, b) <= 1.01]; sh = [(x, y) for x in np.arange(-88, 1, 5.) for y in np.arange(-38, 39, 4.) if np.hypot(x, y) > 6]; n0, g0 = at(0, 0); R = []; W = []
    for x, y in sh:
        q = np.array([at(x + a, y + b) for a, b in near]); W.append(q[near.index((0, 0)), 1])
        R.append(q[:, 0] / np.sqrt(np.maximum(q[:, 1], 1e-9)))
    R, W = np.array(R), np.array(W); g = W > .6 * g0; R = R[g]; e = R[:, near.index((0, 0))]; md, sd = np.median(e), 1.4826 * np.median(abs(e - np.median(e))); m = R.max(1); q = np.array([(lambda a: a[0] / a[1]**.5)(at(a, b)) for a, b in near]); best = (q.max() - md) / sd
    print(f'{tag}: {len(t)} bins; fixed place S/N {(n0 / g0**.5 - md) / sd:.2f} (over scatter; std gives {(n0 / g0**.5 - e.mean()) / e.std():.2f}), formal {n0 / g0**.5:.2f}; best within 1 px {best:.2f} at {near[int(q.argmax())]}; {len(e)} shifted places: fixed as high {(e >= n0 / g0**.5).sum()}, best as high {(m >= q.max()).sum()}, highest best {(m.max() - md) / sd:.2f}; light {n0 / g0:.3f} e/s, Tmag {20.44 - 2.5 * np.log10(max(n0 / g0, 1e-3)):.2f}, V {21.09 - 2.5 * np.log10(max(n0 / g0, 1e-3)):.2f}', flush=True)
    return at, md, sd


def run():
    at, md, sd = stack(tag='all'); print('5 x 5 map, S/N, rows from +2 down to -2, columns -2 to +2'); [print('  ', ' '.join(f'{(lambda a: (a[0] / a[1]**.5 - md) / sd)(at(x, y)):5.1f}' for x in range(-2, 3))) for y in (2, 1, 0, -1, -2)]
    m = 2843.7; stack(tag='first half', sel=lambda t: t < m); stack(tag='second half', sel=lambda t: t >= m); stack(tag='odd 3 h bins', sel=lambda t: np.floor((t - 2825) * 8) % 2 == 1); stack(tag='even 3 h bins', sel=lambda t: np.floor((t - 2825) * 8) % 2 == 0); [stack(n, tag=f'{n} low-rank parts') for n in (2, 10)]


if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
