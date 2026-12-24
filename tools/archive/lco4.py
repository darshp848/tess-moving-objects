"""Peak 4 in 58 LCO 1 m frames of 2021-12-29 to 2022-01-05: one block at a time, and all along the orbit. Catalogued Pan-STARRS stars are masked in every frame. Rule: RULES.txt, 14:02 UTC."""
import sys, json, io, glob, os, math, numpy as np, night, ls1, pickle, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from concurrent.futures import ProcessPoolExecutor
S = '/tmp/claude-0/s/710951617327/scratchpad/'; SC = .3893; H0 = 700
import eph; eph.SITES.update(Z24=(343.48848, .881475, .471460), Z31=(343.48835, .881474, .471457), V37=(255.98483, .861053, .507428), V39=(255.98483, .861053, .507427))
CODE = {'tfn1m014': 'Z31', 'tfn1m001': 'Z24', 'elp1m008': 'V37', 'elp1m006': 'V39'}
def setup(): night.setup('../../results/archive/peak4_orbit3.json', dict(g=22.95, r=22.35, i=22.1, z=21.95), 35.34 * 34.5, box=4.)
def cat(ra, de):
    f = S + f'pst_{ra:.2f}_{de:.2f}.npy'
    if os.path.exists(f): return np.load(f)
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', dict(ra=f'{ra:.6f}', dec=f'{de:.6f}', radius=.035, pagesize=50000, columns='[raStack,decStack,gPSFMag,rPSFMag,iPSFMag,zPSFMag]')).text; A = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); m = np.where(A[:, 4] > 0, A[:, 4], np.where(A[:, 3] > 0, A[:, 3] - .5, np.where(A[:, 5] > 0, A[:, 5] + .2, 99))); A = np.c_[A[:, :2], m][m < 90]; np.save(f, A); return A
def load(f):
    setup(); h = fits.open(f); H = h['SCI'].header; nm = os.path.basename(f)[:-8]; w = WCS(H); jd = H['MJD-OBS'] + 2400000.5 + H['EXPTIME'] / 172800; site = CODE[nm[:8]]; ra, de, C, dm = night.place(jd, site); x, y = map(int, w.all_world2pix(ra, de, 0)); ny, nx = h['SCI'].data.shape
    x0, x1, y0, y1 = max(0, x - H0), min(nx, x + H0), max(0, y - H0), min(ny, y + H0); a = h['SCI'].data[y0:y1, x0:x1].astype(float); b = (h['BPM'].data[y0:y1, x0:x1] > 0) | ~np.isfinite(a); b |= a > 90000; w.wcs.crpix -= [x0, y0]; im = dict(a=np.where(b, np.nanmedian(a), a), bad=b, w=w, jd=jd, site=site, filt='i', name=nm, scale=SC, fwhm=H['L1FWHM'] / SC, gmin=13.5); h.close(); night.prepare(im, SC, 0, rad=.1)
    if 'S' not in im: return dict(name=nm, n=im.get('nstar'))
    A = cat(ra, de); X, Y = night.topix(im, A[:, 0], A[:, 1]); fw = im['sg'] * 2.355; peak = 10 ** (.4 * (im['zp'] - A[:, 2])) / (2 * math.pi * im['sg'] ** 2); lim = .25 * im['sd']; R = np.where(peak > lim, im['sg'] * np.sqrt(2 * np.log(np.maximum(peak / lim, 1.01))) * 1.15, 0); R = np.where(A[:, 2] < 17, R * 1.4, R); M = np.zeros(im['s'].shape, bool); yy, xx = np.indices(M.shape)
    for u, v, r in zip(X, Y, R):
        if r <= 0 or not (-r < u < M.shape[1] + r and -r < v < M.shape[0] + r): continue
        i0, i1, j0, j1 = int(max(0, u - r - 1)), int(max(0, u + r + 2)), int(max(0, v - r - 1)), int(max(0, v + r + 2)); M[j0:j1, i0:i1] |= np.hypot(xx[j0:j1, i0:i1] - u, yy[j0:j1, i0:i1] - v) < r
    im['bad'] = im['bad'] | M; im['mask_place'] = bool(M[int(np.clip(night.topix(im, np.array([ra]), np.array([de]))[1][0], 0, M.shape[0] - 1)), int(np.clip(night.topix(im, np.array([ra]), np.array([de]))[0][0], 0, M.shape[1] - 1))]); im['mask_frac'] = float(M.mean()); im.pop('a'); return im
def test(name, ims, nctl, half=66.):
    st = night.stack(ims, half); used = [i for i, p in zip(ims, st['per']) if p['w'] > 0]; o = dict(name=name, frames=len(ims), used=len(used))
    if not used: return o, st
    c, s = night.noise(st); C = np.mean([i['C'] for i in used], 0); wt = np.array([p['w'] for p in st['per']]); wt /= wt.sum(); sge = float(np.sqrt(sum(a * p['sg'] ** 2 for a, p in zip(wt, st['per'])))); m = st['n']; o.update(jd_mid=float(sum(a * i['jd'] for a, i in zip(wt, ims))), expected=float(np.sqrt(st['den'][m, m]) / s), noise_scale=float(s), at_place=float((st['Z'][m, m] - c) / s), fwhm=sge * st['g'] * 2.355); p = night.peak(st, C, 0, 0, c, s)
    if p: o.update(sn=p['sn'], dE=p['E'], dN=p['N'], width=float(night.width(st, p['E'], p['N'], sge)[0]), rel_flux=float(p['A']))
    rng = np.random.default_rng(5); q = []; good = st['den'] > .5 * st['den'][m, m]; t = 0
    while len(q) < nctl and t < 20000:
        t += 1; e, n = rng.uniform(-half + 6, half - 6, 2)
        if math.hypot(e, n) < 8 or not good[int(round(n / st['g'])) + m, int(round(e / st['g'])) + m]: continue
        z = night.peak(st, C, e, n, c, s); q.append(z['sn'] if z else 0)
    o.update(controls=len(q), control_max=max(q or [0]), control_as_high=sum(v >= o.get('sn', 99) for v in q), control_ge5=sum(v >= 5 for v in q))
    if p and p['sn'] > 3: o['inj'] = night.inject(st, 1., c, s, C)
    return o, st
if __name__ == '__main__':
    setup(); fl = sorted(glob.glob(S + 'lco4/*.fz'))
    for f in fl[::3]:
        n = os.path.basename(f)
    with ProcessPoolExecutor(3) as ex: I = list(ex.map(load, fl))
    for i in I: print(i['name'], *(['no tie', i['n']] if 'S' not in i else ['fwhm %.2f zp %.2f stars %d S/N %.2f masked %.2f place masked %s' % (i['sg'] * 2.355 * SC, i['zp'], i['nstar'], i['S'] / i['sd'] / math.sqrt(4 * math.pi) / i['sg'], i['mask_frac'], i['mask_place'])]), flush=True)
    I = [i for i in I if 'S' in i]; pickle.dump(I, open(S + 'lco4.pkl', 'wb')); B = {}
    for i in I: B.setdefault((i['name'][:8], int(i['jd'] - .2)), []).append(i)
    O = []
    for k, v in sorted(B.items(), key=lambda t: t[1][0]['jd']): o, _ = test('%s %s' % (Time(v[0]['jd'], format='jd').iso[:16], v[0]['site']), v, 200); O.append(o); print({a: (round(b, 2) if isinstance(b, float) else b) for a, b in o.items() if a != 'inj'}, flush=True)
    o, st = test('all', I, 200); O.append(o); print({a: (round(b, 2) if isinstance(b, float) else b) for a, b in o.items()}); json.dump(O, open('../../results/archive/p4_lco.json', 'w'), indent=0, default=float); pickle.dump(st, open(S + 'lco4_st.pkl', 'wb'))
