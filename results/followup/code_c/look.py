"""Test one DECam image: all sources at S/N >= 5 near the region, the same places on other nights, 50 shifted places. python look.py 180922z"""
from region import *; import archives as A, re, io, gzip, os, pickle, gc; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter, median_filter
CUT = '../cut'; os.makedirs(CUT, exist_ok=True)

def cut(ccd, ra, de, half, layer='ls-dr10'):
    """Cutout of a calibrated CCD (half in px); only the cutout is kept."""
    f = f'{CUT}/{ccd}_{ra:.3f}_{half}.npz'
    if not os.path.exists(f):
        b = A.get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/{ccd}', timeout=120).content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        h = fits.open(io.BytesIO(b))[-1]; w = WCS(h.header); x, y = (int(round(float(v))) for v in w.all_world2pix(ra, de, 0)); x0, y0 = max(0, x - half), max(0, y - half)
        a = np.array(h.data[y0:max(y + half + 1, 0), x0:max(x + half + 1, 0)], 'f4')
        if a.size: yy, xx = np.indices(a.shape); r, d = w.all_pix2world(xx + x0, yy + y0, 0)
        else: r = d = a
        np.savez_compressed(f, a=a, r=r, d=d, hdr=h.header.tostring()); del h, b; gc.collect()
    z = np.load(f); return z['a'].astype(float), z['r'], z['d'], fits.Header.fromstring(str(z['hdr']))

def snmap(a, sig=1.75, box=0):
    """Matched filter S/N for a round star; noise from the local scatter of the filtered image."""
    bad = ~np.isfinite(a) | (a == 0); s = np.where(bad, np.nan, a); med = np.nanmedian(s); s = np.where(bad, 0, s - med)
    nz = 1.48 * np.median(abs(s[~bad])); c = np.clip(s, -5 * nz, 5 * nz); W = np.where(abs(s) < 4 * nz, 1., 0) * ~bad
    bk = gaussian_filter(c * W, 25) / np.maximum(gaussian_filter(W, 25), .05); s = np.where(bad, 0, s - bk)
    G = gaussian_filter(s, sig); v = G[~bad]; sd = 1.48 * np.median(abs(v - np.median(v))); return G / sd, s, bad, sd

def listing(ra, de, layer='ls-dr10'):
    t = A.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer)).text
    return sorted(set(re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6}\w*)' % layer, t)), key=lambda q: q[1])

def width(s, x, y, n=6):
    y, x = int(y), int(x); c = s[max(0, y - n):y + n + 1, max(0, x - n):x + n + 1]; yy, xx = np.indices(c.shape); yy = yy - min(n, y); xx = xx - min(n, x)
    g = np.exp(-(xx ** 2 + yy ** 2) / 2 / 2.2 ** 2); 
    for _ in range(6):                                  # adaptive second moment, gaussian weight
        f = (c * g).sum(); 
        if f <= 0: return np.nan
        m = (c * g * (xx ** 2 + yy ** 2)).sum() / f / 2
        if m <= 0.05: return np.nan
        return float(1 / np.sqrt(max(1 / m - 1 / 2.2 ** 2, 1e-3)))

def test(k, nother=16):
    ccd, t = IM[k]; c, H, L, h, xy, el = region(Time(t).mjd); cd = np.cos(np.radians(c[1])); half = int(h / .262) + 330
    a, R, De, hd = cut(ccd, *c, half); fw = hd.get('FWHM', 4.2); sig = fw / 2.355; sn, s, bad, sd = snmap(a, sig); print(k, ccd, 'shape', a.shape, 'bad share', bad.mean().round(4), 'FWHM px', fw, {q: hd.get(q) for q in ('MAGZERO', 'EXPTIME', 'DATE-OBS', 'FILTER', 'MJD-OBS')}, flush=True)
    E, N = (R - c[0]) * cd * 3600, (De - c[1]) * 3600
    def dens(e, n):
        i, j = np.rint(np.asarray(n) + h).astype(int), np.rint(np.asarray(e) + h).astype(int); o = (i >= 0) & (j >= 0) & (i < H.shape[0]) & (j < H.shape[1]); return np.where(o, H[np.clip(i, 0, H.shape[0] - 1), np.clip(j, 0, H.shape[1] - 1)], 0)
    pk = (sn == maximum_filter(sn, 7)) & (sn >= 5) & ~bad; pk[:15] = pk[-15:] = False; pk[:, :15] = pk[:, -15:] = False; yy, xx = np.where(pk); night = ccd.split('-')[1]
    oth = {}
    for de_, dn in ((0, 0), (-50, 20), (30, -12), (-85, 30)): 
        for q in listing(c[0] + de_ / 3600 / cd, c[1] + dn / 3600): oth[q[0]] = q[1]
    me = re.search(r'c4d_(\d{6})', oth.get(ccd, 'c4d_' + k[:6])).group(1); O = [(i, n) for i, n in oth.items() if me not in n and '_u_' not in n and '_Y_' not in n]
    rank = {'r': 0, 'i': 1, 'g': 2, 'z': 0}; O.sort(key=lambda q: rank.get(re.search(r'_oo[a-z]_(\w)_', q[1]).group(1), 3)); print('other exposures', len(O))
    best = np.full(len(yy), -9.); cnt = np.zeros(len(yy), int); used = []
    for i, n in O:
        if len(used) >= nother and cnt.min() >= 5: break
        try: b, r2, d2, h2 = cut(i, *c, half)
        except Exception as e: print('  not read', i, str(e)[:80]); continue
        if min(b.shape) < 60: continue
        q, _, bd, _ = snmap(b, h2.get('FWHM', 4.2) / 2.355); used.append(n)
        # local linear map sky -> pixel
        M = np.c_[(r2 - c[0]).ravel()[::97] * cd * 3600, (d2 - c[1]).ravel()[::97] * 3600, np.ones(r2.size)[::97]]; Y, X = np.unravel_index(np.arange(r2.size)[::97], r2.shape); K = np.linalg.lstsq(M, np.c_[X, Y], rcond=None)[0]
        P2 = np.c_[E[yy, xx], N[yy, xx], np.ones(len(yy))] @ K; mx = maximum_filter(np.where(bd, -99, q), footprint=np.hypot(*np.mgrid[-2:3, -2:3]) <= 2.3)
        ix, iy = np.rint(P2).astype(int).T; o = (ix >= 3) & (iy >= 3) & (ix < b.shape[1] - 3) & (iy < b.shape[0] - 3); v = np.full(len(yy), -99.); v[o] = mx[iy[o], ix[o]]; ok = v > -50; cnt += ok; best = np.where(ok, np.maximum(best, v), best)
    print('other nights used', len(used), 'images per place', cnt.min(), np.median(cnt), flush=True)
    dn = dens(E[yy, xx], N[yy, xx]); tr = (best < 3.5) & (cnt >= 5); st = (best > 30) & (sn[yy, xx] > 25); ws = np.nanmedian([width(s, xx[i], yy[i]) for i in np.where(st)[0][:60]])
    print('sources S/N>=5:', len(yy), 'in 99% region', (dn >= L[.99]).sum(), '| not on other nights:', tr.sum(), 'in 99%', (tr & (dn >= L[.99])).sum(), 'in 95%', (tr & (dn >= L[.95])).sum(), '| area searched sq arcsec', round((~bad).sum() * .262 ** 2), 'star width px', round(ws, 2))
    T = [dict(E=float(E[y, x]), N=float(N[y, x]), ra=float(R[y, x]), dec=float(De[y, x]), sn=float(sn[y, x]), other=float(b_), n=int(n_), width=width(s, x, y), in95=bool(q >= L[.95]), in99=bool(q >= L[.99]), x=int(x), y=int(y), tr=bool(t_)) for y, x, b_, n_, q, t_ in zip(yy, xx, best, cnt, dn, tr)]
    f_ = lambda q: '   ' + ' '.join(f'{a_}={b_:.5f}' if a_ in ('ra', 'dec') else f'{a_}={b_:.2f}' if isinstance(b_, float) else f'{a_}={b_}' for a_, b_ in q.items())
    print('all sources in the 99% region, seen on other nights or not:'); [print(f_(q)) for q in sorted(T, key=lambda q: -q['sn']) if q['in99']]
    print('sources anywhere that are absent on other nights:'); [print(f_(q)) for q in sorted(T, key=lambda q: -q['sn'])[:400] if q['tr']]
    rng = np.random.default_rng(1); cn = n = 0; e_, n_ = E[yy[tr], xx[tr]], N[yy[tr], xx[tr]]; lim = np.abs(E).max() - 40
    while n < 50:
        o = rng.uniform(-1, 1, 2) * [lim, lim]
        if np.hypot(*o) < 25: continue
        n += 1; cn += (dens(e_ - o[0], n_ - o[1]) >= L[.95]).any()
    print('shifted places with a pass (shape not asked):', cn, 'of 50'); json.dump(dict(image=k, center=c.tolist(), star_width=float(ws), used=used, cands=T, shifted=int(cn)), open(f'../cand_{k}.json', 'w'), indent=1)
if __name__ == '__main__': test(sys.argv[1])
