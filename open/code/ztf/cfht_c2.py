"""CFHT MegaCam exposures of one night (minutes apart): sources that move as an orbit of the cloud must. python cfht_c2.py C2 [dm ...]
Every image: sep, own zero point from the header. Movers: seen in at least MINI images, straight line, rate inside the range of the cloud, no source at the same place in the images at the other end.
Planted stars: Gaussian of the measured width at random orbits of the cloud, V - 0.2 (gri is close to r) and 0.7 mag fainter."""
import sys, os, glob, json, itertools, warnings, numpy as np, sep, cloud
from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree
warnings.filterwarnings('ignore'); S = os.environ['S'] + '/ztf/'
def load(no):
    out = []
    for f in sorted(glob.glob(f'{S}cfht/{no}_*p.fits')):
        h = fits.open(f)
        if len(h) < 2: print(f, 'no chip'); continue
        H = h[1].header; t = H['MJD-OBS'] + H['EXPTIME'] / 172800; out.append(dict(f=os.path.basename(f), t=t, zp=H.get('PHOT_C', 27.1) - ZOFF.get(os.path.basename(f).split('_')[-1][:8], 0) + 2.5 * np.log10(H['EXPTIME']), chips=[(x.name, x.data.astype('f4'), WCS(x.header), x.header) for x in h if x.data is not None and min(x.shape) > 60]))
    return out
def wh(im):
    q = []
    for n, d, w, H in im['chips']: b = sep.Background(d.copy(order='C'), mask=~np.isfinite(d) | (d < 1), bw=128, bh=128); o = sep.extract(np.nan_to_num(d - b.back()), 5., err=b.rms(), minarea=5); g = (o['flag'] == 0) & (o['peak'] < 20000) & (o['peak'] > 300); q += list(2.0 * np.sqrt(np.log(2) * (o['a'][g]**2 + o['b'][g]**2)))
    return float(np.median(q))
def cat(im, plants=(), thr=1.5, back=None):
    out = []
    for ci, (n, d, w, H) in enumerate(im['chips']):
        d = d.copy(order='C'); bad = ~np.isfinite(d) | (d < 1); s = im['fw'] / 2.355; yy, xx = np.mgrid[-15:16, -15:16]
        for ra, de, m in plants:
            if back is not None and back[1] is not None and ci in back[1]: c_ = np.cos(np.radians(de)); q_ = np.array([1, (ra - back[0][0]) * c_ * 36, (de - back[0][1]) * 36]) @ back[1][ci] / 3600; ra, de = ra - q_[0] / c_, de - q_[1]          # undo the tie, so that the planted star moves right in the tied frame
            x, y = w.all_world2pix(ra, de, 0); ix, iy = int(round(float(x))), int(round(float(y)))
            if 16 < ix < d.shape[1] - 16 and 16 < iy < d.shape[0] - 16: g = np.exp(-((xx + ix - x)**2 + (yy + iy - y)**2) / 2 / s**2); F = 10**(-.4 * (m - im['zp'])); d[iy - 15:iy + 16, ix - 15:ix + 16] += np.random.default_rng(int(1e3 * float(x))).normal(g / g.sum() * F, np.sqrt(np.maximum(g / g.sum() * F / H.get('GAIN', 1.6), 0)))
        b = sep.Background(d, mask=bad, bw=64, bh=64); e = b.rms(); D = np.where(bad, 0, d - b.back()); k = np.exp(-(xx**2 + yy**2) / 2 / s**2)[8:23, 8:23]; o = sep.extract(D.astype('f4'), thr, err=e, mask=bad, filter_kernel=k, minarea=5, deblend_cont=.003); wx, wy, _ = sep.winpos(D.astype('f4'), o['x'], o['y'], np.full(len(o), s)); r = 1. * im['fw']; fl, fe, _ = sep.sum_circle(D.astype('f4'), wx, wy, r, err=e, gain=H.get('GAIN', 1.6)); a, dd = w.all_pix2world(wx, wy, 0); fw = 2 * np.sqrt(np.log(2) * (o['a']**2 + o['b']**2)); c = 1 - np.exp(-r * r / 2 / s / s)
        ok = fl / fe > 5; out.append(np.c_[a, dd, im['zp'] - 2.5 * np.log10(np.maximum(fl, 1e-3) / c), fl / fe, fw / im['fw'], wx, wy, np.full(len(wx), ci)][ok])
    return np.concatenate(out)
ZOFF = {'2501142p': 1.37, '2501143p': 1.22, '2501144p': 1.06, '2501145p': 1.53}          # header zero point minus Pan-STARRS r of 25 to 27 stars (thin cloud); PSF magnitudes
STAR = False; REF = lambda n: [1, 0] + list(range(2, n))
def tie(cats, off=None):
    """Bring every list onto the first: per chip a plane of offsets (the header WCS leaves 0.1 to 0.7 arcsec between dithered exposures)."""
    c = np.cos(np.radians(np.median(cats[0][:, 1]))); s_ = np.array([c, 1]) * 3600; z = cats[0][:, :2].mean(0) if off is None else off[0]; a = cats[0]; F = lambda q: np.c_[np.ones(len(q)), (q[:, :2] - z) * s_ / 100]
    if off is None:
        off = [z]; g0 = a[:, 3] > 10; A = a[g0, :2] * s_; tr = cKDTree(A)
        for b in cats[1:]:
            o = {}
            for ch in np.unique(b[:, 7]):
                g = b[(b[:, 7] == ch) & (b[:, 3] > 10)]; d, k = tr.query(g[:, :2] * s_, distance_upper_bound=1.5); m = np.isfinite(d); L = A[k[m]] - g[m, :2] * s_; X = F(g[m]); u = np.ones(len(L), bool); co = np.zeros((3, 2))
                for it in range(8):
                    q = 3 if u.sum() >= 8 else 1; co = np.zeros((3, 2)); co[:q] = np.linalg.lstsq(X[u, :q], L[u], rcond=None)[0]; e = np.hypot(*(L - X @ co).T); u = e < max(.12, 3 * np.median(e[u]))
                o[ch] = co; print('  tie chip', int(ch), int(u.sum()), 'of', len(g), 'median rest', round(float(np.median(e[u])), 3), 'arcsec')
            off.append(o)
    for b, o in zip(cats[1:], off[1:]):
        for ch, co in o.items(): g = b[:, 7] == ch; b[g, :2] += F(b[g]) @ co / s_
    return off
def movers(I, cats, P, mags, tol=.2, mini=3):
    """Chains of at least MINI images along the motion of the cloud (its spread is under 0.1 arcsec here), straight within TOL, inside 1.2 mag of TESS, start in the cloud."""
    T = np.array([i['t'] for i in I]); a0, d0 = np.median(P[0][0]), np.median(P[0][1]); c = np.cos(np.radians(d0)); pl = lambda a, d: np.c_[(a - a0) * c, d - d0] * 3600; Q = np.array([pl(*p) for p in P]); D = Q - Q[0]; mv = np.median(D, 1); sp = np.abs(D[-1] - mv[-1]).max(); X = [pl(x[:, 0], x[:, 1]) - m for x, m in zip(cats, mv)]; tr = [cKDTree(x) for x in X]; ct = cKDTree(Q[0]); out = {}
    for s0 in range(len(I) - mini + 1):
        for i in range(len(X[s0])):
            f = {s0: i}
            for j in range(len(I)):
                if j != s0:
                    d, k = tr[j].query(X[s0][i], distance_upper_bound=tol + sp)
                    if np.isfinite(d): f[j] = k
            if len(f) < mini: continue
            q = np.array([cats[j][k] for j, k in f.items()]); x = np.array([X[j][k] for j, k in f.items()]).mean(0); still = np.array([pl(cats[j][k, 0], cats[j][k, 1])[0] for j, k in f.items()]); tt = T[list(f)]
            if not mags[0] < np.median(q[:, 2]) < mags[1]: continue
            v = np.polyfit(tt - tt.mean(), still, 1)[0] if len(tt) > 1 else np.zeros(2); vc = np.polyfit(T - T.mean(), mv, 1)[0]; out[tuple(sorted(f.items()))] = dict(place=x.round(2).tolist(), images=sorted(int(k) for k in f), n=len(f), rate=(v / 24).round(1).tolist(), cloud_rate=(vc / 24).round(1).tolist(), rms=round(float(np.sqrt(((np.array([X[j][k] for j, k in f.items()]) - x)**2).mean())), 3), mag=round(float(np.median(q[:, 2])), 2), snr=q[:, 3].round(0).tolist(), width=q[:, 4].round(2).tolist(), to_cloud=round(float(ct.query(x)[0]), 1), ra=round(float(a0 + x[0] / 3600 / c), 6), dec=round(float(d0 + x[1] / 3600), 6))
    return [o for o in out.values() if .5 < np.median(o['width']) < 1.7 or not STAR], mv
if __name__ == '__main__':
    no = sys.argv[1]; C = cloud.Cloud(no, n=4000); I = load(no); I = [I[k] for k in REF(len(I))]; r = C.o['V'] - .2; P = [C.places(i['t'], 'cfht') for i in I]
    for i in I: i['fw'] = wh(i)
    cov = np.array([np.any([(lambda x, y: (x > 12) & (y > 12) & (x < d.shape[1] - 12) & (y < d.shape[0] - 12))(*w.all_world2pix(p[0], p[1], 0)) for n, d, w, H in i['chips']], 0) for i, p in zip(I, P)]); print(no, 'day %.1f' % (I[0]['t'] - C.mjd0), 'images', len(I), 'FWHM px', [round(i['fw'], 2) for i in I], 'arcsec/px', round(float(abs(I[0]['chips'][0][2].proj_plane_pixel_scales()[0].value) * 3600), 3), 'cloud on 3 or more', round(float((cov.sum(0) >= min(3, len(I))).mean()), 3), 'on 2 or more', round(float((cov.sum(0) >= 2).mean()), 3), flush=True)
    c = [cat(i) for i in I]; off = tie(c); print('sources', [len(x) for x in c], 'mag at S/N 5-6: ', [round(float(np.median(x[(x[:, 3] < 6), 2])), 2) for x in c]); M, mv = movers(I, c, P, (r - 1.2, r + 1.7)); print('motion first to last', mv[-1].round(2)); res = dict(day=I[0]['t'] - C.mjd0, cover3=float((cov.sum(0) >= 3).mean()), found=M)
    for m in sorted(M, key=lambda m: m['rms'])[:15]: print('  ', m)
    rg = np.random.default_rng(3); st = np.hypot(*mv[-1])
    for dm in (0, .7):
        k = rg.choice(4000, 100, replace=False); c = [cat(i, [(p[0][o], p[1][o], r + dm) for o in k], back=(off[0], None if j == 0 else off[j])) for j, (i, p) in enumerate(zip(I, P))]; tie(c, off); G, _ = movers(I, c, P, (r - 1.2, r + 1.7)); c0 = np.cos(np.radians(P[0][1][0])); hit = [any(np.hypot((g['ra'] - P[0][0][o]) * c0, g['dec'] - P[0][1][o]) * 3600 < .6 for g in G) for o in k]; res['planted_%.1f' % (r + dm)] = float(np.mean(hit)); print('planted r %.2f: found %d of %d (off the chips count as missed), chains in all %d' % (r + dm, sum(hit), len(k), len(G)), flush=True)
    json.dump(res, open(f'{S}res/cfht_{no}.json', 'w'), default=float)
