"""Reviewer step 2: own forced photometry on every warp along the strip and along sideways-moved strips.
phot.py CUTDIR PLACES.npz OUTDIR
Own choices (not the author's): Gaussian-weighted flux (width from the stars of the image), box-mean background on source-masked pixels,
star scale from aperture sums (radius 4 arcsec) of stack stars, stack taken off in the weighted image, mask where scaled stack light > 3 noise,
noise from the scatter in 5 x 5 tiles. Sideways moves at right angles to the LOCAL strip of each exposure."""
import sys, os, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import sep
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import uniform_filter, median_filter, binary_dilation, map_coordinates
from scipy.signal import fftconvolve; from scipy.interpolate import CubicSpline
HERE = os.path.dirname(os.path.abspath(__file__)); A14 = os.path.dirname(os.path.dirname(HERE))
CUT, PL, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
SG = np.arange(-105, 105.01, .25); TG = np.arange(-2, 2.01, .5); OFF = np.r_[-np.arange(5, 60.1, 1.)[::-1], 0, np.arange(5, 60.1, 1.)]
def load(f):
    z = np.load(f)
    if 'empty' in z.files: return None
    h = json.loads(str(z['hd'])); d = z['d'].astype(float)
    if 'BSOFTEN' in h: d = h['BOFFSET'] + h['BSOFTEN'] * 2 * np.sinh(d * np.log(10) / 2.5)
    return d, WCS(fits.Header.fromstring(str(z['wcs']))), h
def mad(v): v = v[np.isfinite(v)]; m = np.median(v); return m, 1.4826 * np.median(abs(v - m))
def back(d):
    """background: mean of good, source-free pixels in a 61 pixel box, twice"""
    bad = ~np.isfinite(d); m, s = mad(d); src = np.zeros_like(bad); B = np.full(d.shape, m)
    for _ in range(2):
        src = binary_dilation(np.nan_to_num(d - B) > 2.5 * s, iterations=3); g = (~bad & ~src).astype(float); n = uniform_filter(g, 61, mode='constant'); B = np.where(n > .05, uniform_filter(np.where(g > 0, d, 0), 61, mode='constant') / np.maximum(n, 1e-9), m)
    r = np.where(bad, 0, d - B); return r, bad, mad((d - B)[~bad & ~src])[1]
def spikes(r, bad, s):
    md = median_filter(r, 3); return binary_dilation(~bad & (r > 5 * s) & (r > 2.5 * np.maximum(md, s)), np.ones((3, 3)))
def gauss(sig): n = int(4 * sig) + 1; y, x = np.mgrid[-n:n+1, -n:n+1]; g = np.exp(-(x * x + y * y) / 2 / sig**2); return g / g.sum()
def wflux(r, bad, G):
    g = (~bad).astype(float); den = fftconvolve(g, G * G, 'same'); F = fftconvolve(r * g, G, 'same') / np.maximum(den, 1e-12); F[(den < .7 * (G * G).sum()) | bad] = np.nan; return F
def measure(fw, fs):
    a, b = load(fw), load(fs)
    if a is None or b is None: return 'edge'
    d, wcs, h = a; e0, w2, h2 = b
    X, Y = w2.all_world2pix(*wcs.all_pix2world(0, 0, 0), 0); i0, j0 = int(round(float(X))), int(round(float(Y)))
    if abs(float(X) - i0) > .02 or abs(float(Y) - j0) > .02: return 'grids differ'
    e = np.full(d.shape, np.nan); a0, b0 = max(0, -i0), max(0, -j0); a1, b1 = min(d.shape[1], e0.shape[1] - i0), min(d.shape[0], e0.shape[0] - j0); e[b0:b1, a0:a1] = e0[b0+j0:b1+j0, a0+i0:a1+i0]
    rs, bs, ss = back(e); rw, bw, sw = back(d); bw = bw | spikes(rw, bw, sw); rw[bw] = 0
    # stars: found in the stack, bright, not saturated, alone
    ob = sep.extract(rs.astype(np.float32).copy(order='C'), 10, err=ss, mask=bs, minarea=6); H, W = d.shape
    ob = ob[(ob['flag'] == 0) & (ob['x'] > 25) & (ob['x'] < W - 25) & (ob['y'] > 25) & (ob['y'] < H - 25) & (ob['a'] / ob['b'] < 1.4)]
    if len(ob) < 5: return 'fewer than 5 stars'
    size = np.sqrt(ob['a'] * ob['b']); ob = ob[size < 1.4 * np.median(size)]; ob = ob[np.argsort(-ob['flux'])]; ob = ob[int(len(ob) > 12) * 2:][:50]         # drop the two brightest (saturation)
    iy, ix = np.round(ob['y']).astype(int), np.round(ob['x']).astype(int)
    ok = np.array([not (bw[y-8:y+9, x-8:x+9].any() or bs[y-16:y+17, x-16:x+17].any()) for y, x in zip(iy, ix)]); iy, ix = iy[ok], ix[ok]
    if len(iy) < 5: return 'fewer than 5 unmasked stars'
    # width of the weight: the one that gives the stars of the warp the best S/N
    best = None
    for sig in np.arange(1.6, 8.1, .4):
        G = gauss(sig); n = G.shape[0] // 2
        if n > 24: break
        v = np.median([(rw[y-n:y+n+1, x-n:x+n+1] * G).sum() / np.sqrt((G * G).sum()) / max(rw[y-8:y+9, x-8:x+9].sum(), 1e-9) for y, x in zip(iy, ix)])
        if best is None or v > best[0]: best = (v, sig)
    sig = best[1]; G = gauss(sig); Fw = wflux(rw, bw, G); Fs = wflux(rs, bs, G)
    yy, xx = np.mgrid[-16:17, -16:17]; ap = (xx * xx + yy * yy) <= 16**2; aps = np.array([(rs[y-16:y+17, x-16:x+17] * ap).sum() for y, x in zip(iy, ix)])
    fw_, fs_ = Fw[iy, ix], Fs[iy, ix]; k = np.isfinite(fw_ + fs_) & (fs_ > 0) & (aps > 0) & (fw_ > 0)
    if k.sum() < 5: return 'fewer than 5 common stars'
    kk = float(np.median(fw_[k] / fs_[k])); ratio = float(np.median(fw_[k] / aps[k])); sc = np.std(np.log(fw_[k] / aps[k]))
    D = Fw - kk * Fs; m0, s0 = mad(D); mask = ~np.isfinite(D) | binary_dilation(kk * np.nan_to_num(Fs) > 3 * s0, iterations=2); D[mask] = np.nan
    sd = np.zeros(D.shape); med = np.zeros(D.shape); n = 5
    for i in range(n):
        for j in range(n):
            sl = (slice(i * H // n, (i + 1) * H // n), slice(j * W // n, (j + 1) * W // n)); v = D[sl]; v = v[np.isfinite(v)]
            med[sl], sd[sl] = mad(v) if len(v) > 2000 else (m0, s0)
    return dict(D=D - med, sd=sd, wcs=wcs, scale25=float(h2['EXPTIME']) * ratio, exps=float(h2['EXPTIME']), exp=float(h['EXPTIME']), sig=sig, nstar=int(k.sum()), kk=kk, scatter=float(sc), masked=float(mask.mean()))
if __name__ == '__main__':
    Z = np.load(PL); P = Z['P']; sn = Z['s']; L = json.load(open(A14 + '/ps1_all.json')); info = []
    for i, q in enumerate(L):
        # places: (T, S) in ra, dec; t by a parabola through t = -2, 0, 2
        R = np.array([[CubicSpline(sn, P[a, :, i, c])(SG) for a in range(3)] for c in (0, 1)])       # (2, 3, S)
        c2 = (R[:, 0] + R[:, 2] - 2 * R[:, 1]) / 8; c1 = (R[:, 2] - R[:, 0]) / 4; tr = R[:, 1][:, None] + c1[:, None] * TG[None, :, None] + c2[:, None] * TG[None, :, None]**2      # (2, T, S)
        cd = np.cos(np.radians(tr[1].mean())); du = np.array([(tr[0, 4, -1] - tr[0, 4, 0]) * cd, tr[1, 4, -1] - tr[1, 4, 0]]); du /= np.hypot(*du); perp = np.array([-du[1], du[0]])      # local strip direction (east, north)
        ra = tr[0][None] + OFF[:, None, None] * perp[0] / 3600 / cd; de = tr[1][None] + OFF[:, None, None] * perp[1] / 3600
        same = sum(1 for p in L if p['band'] == q['band'] and int(p['mjd']) == int(q['mjd'])); val = None; rec = dict(id=q['id'], band=q['band'], mjd=q['mjd'], mag=float(Z['mag'][i]), dir=du.tolist(), cells=[])
        for fn in q['files']:
            base = fn.split('/')[-1].replace('rings.v3.skycell.', ''); fw = CUT + '/' + base + '.npz'; fs = CUT + '/' + base.split('.wrp.')[0] + '.stk.%s.unconv.fits.%d.npz' % (q['band'], int(q['mjd']))
            try: m = measure(fw, fs)
            except Exception as ex: m = repr(ex)[:80]
            if isinstance(m, str): rec['cells'].append(dict(file=base, err=m)); continue
            x, y = m['wcs'].all_world2pix(ra.ravel(), de.ravel(), 0); jx, jy = np.round(x).astype(int), np.round(y).astype(int); H, W = m['D'].shape; inb = (jx >= 0) & (jy >= 0) & (jx < W) & (jy < H); jx, jy = jx.clip(0, W - 1), jy.clip(0, H - 1)
            v = np.where(inb, m['D'][jy, jx], np.nan); sd = m['sd'][jy, jx]; share = min(.5, same * m['exp'] / m['exps']); f = 10**(-.4 * (rec['mag'] - 25)) * m['scale25'] * (1 - share)
            z = (v / sd).reshape(ra.shape).astype(np.float32); ee = np.where(np.isfinite(v), f / sd, 0).reshape(ra.shape).astype(np.float32)
            rec['cells'].append(dict(file=base, sig=m['sig'], nstar=m['nstar'], scale25=m['scale25'], share=share, exps=m['exps'], exp=m['exp'], scatter=m['scatter'], masked=m['masked'], e_med=float(np.median(ee[ee > 0])) if (ee > 0).any() else 0., lim5=float(25 - 2.5 * np.log10(5 * np.median(m['sd']) / m['scale25']))))
            if val is None: val = [np.nan_to_num(z), ee]
            else: use = val[1] > 0; val = [np.where(use, val[0], np.nan_to_num(z)), np.where(use, val[1], ee)]
        if val is not None: np.savez(OUT + '/m_%03d.npz' % i, z=val[0], e=val[1])
        info.append(rec); print(i, q['id'], [c.get('err') or (c['sig'], c['nstar'], round(c['e_med'], 2), round(c['lim5'], 2), round(c['masked'], 3)) for c in rec['cells']], flush=True)
    json.dump(info, open(OUT + '/info.json', 'w'), indent=0)
