"""One-night ZTF stacks at a predicted place. python ztf1night.py ORBIT.json NIGHTS.json MINSN OUT.json   (IRSA difference images, each filtered with its own star shape; 4 requests at a time; resumable)"""
import sys, json, os, io, math, re, time, requests, threading, numpy as np, eph, fit, places, ls1
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.signal import fftconvolve; from scipy.ndimage import map_coordinates, uniform_filter
H, G, NZ = 60, .5, dict(zg=.6, zr=0., zi=-.25); D = ls1.SP + '/ztfim'; os.makedirs(D, exist_ok=True); tl = threading.local()
def get(u, p=None):
    for k in range(14):
        try:
            if not hasattr(tl, 's'): tl.s = requests.Session()
            r = tl.s.get(u, params=p, timeout=(15, 40))
            if r.status_code == 404: raise FileNotFoundError(u[-60:])
            if r.ok: return r.content
        except requests.RequestException: tl.s = requests.Session()
        time.sleep(1 + .5 * k)
    raise IOError('no answer ' + u[-60:])
def load(x):
    f = f"{D}/{x['name']}_{x['ra']:.4f}.npz"
    if os.path.exists(f): z = np.load(f); return z['psi'], z['phi'], z['info']
    m = re.match(r'ztf_(\d{4})(\d{4})(\d{6})_', x['name']); b = f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{m[1]}/{m[2]}/{m[3]}/{x['name']}"
    h = next(q for q in fits.open(io.BytesIO(get(b + '_scimrefdiffimg.fits.fz', dict(center=f"{x['ra']:.6f},{x['dec']:.6f}", size='170arcsec', gzip='false')))) if q.data is not None and q.data.ndim == 2); P = fits.open(io.BytesIO(get(b + '_diffimgpsf.fits')))[0].data.astype(float); P /= P.sum()
    d = h.data.astype(float); med = np.nanmedian(d); sd = 1.4826 * np.nanmedian(abs(d - med)); bad = ~np.isfinite(d) | (abs(d - med) > 10 * sd)
    if bad.mean() > .5 or not sd > 0: raise ValueError('mostly blank')
    q2 = np.where(bad, 0, np.clip(d - med, -5 * sd, 5 * sd)) ** 2; loc = np.sqrt(uniform_filter(q2, 15) / np.maximum(uniform_filter((~bad).astype(float), 15), .1)); sd = np.maximum(sd, loc); s = 10 ** (.4 * (h.header['MAGZP'] - 25 - NZ[x['filt']])); w = np.where(bad, 0, 1 / sd ** 2); d = np.where(bad, 0, d - med); k = P[::-1, ::-1]
    psi = s * fftconvolve(d * w, k, 'same'); phi = s * s * np.clip(fftconvolve(w, k * k, 'same'), 0, None); ref = np.median(phi[~bad]); m5 = 25 - 2.5 * math.log10(5 / math.sqrt(ref)); e = phi < .3 * ref; psi[e] = 0; phi[e] = 0; psi = np.where(phi > 0, psi - np.median(psi[phi > 0]), 0); n = np.arange(-H, H + G / 2, G); E, N = np.meshgrid(n, n); X, Y = WCS(h.header).all_world2pix(x['ra'] + E / 3600 / math.cos(math.radians(x['dec'])), x['dec'] + N / 3600, 0)
    yy, xx = np.indices(P.shape); cx, cy = (P * xx).sum(), (P * yy).sum(); A = fftconvolve(P, k, 'same'); fw = 2.355 * math.sqrt((A > A.max() / 2).sum() / math.pi / (2 * math.log(2))) ; o = [map_coordinates(q, [Y, X], order=1, cval=0).astype('f4') for q in (psi, phi)]; info = np.array([m5, fw, h.header['MAGZP']]); np.savez_compressed(f, psi=o[0], phi=o[1], info=info); return o[0], o[1], info
if __name__ == '__main__':
    o = json.load(open(sys.argv[1])); T = [t for t in json.load(open(sys.argv[2])) if t[1] >= float(sys.argv[3])]; R = []; n = np.arange(-H, H + G / 2, G); E, N = np.meshgrid(n, n); rng = np.random.default_rng(4); al = [(i, x) for i, t in enumerate(T) for x in t[2]]; Z = {}; t0 = time.time(); PL = places.places(o, [(x['jd'], 'I41') for _, x in al], n=150)
    for (_, x), p in zip(al, PL): x.update(ra=p['ra'], dec=p['dec'], cov=p['cov'])
    def one(a):
        try: return a[0], a[1], load(a[1])
        except Exception as e: return a[0], a[1], str(e)[:80]
    with ThreadPoolExecutor(4) as ex:
        for c, (i, x, z) in enumerate(ex.map(one, al)):
            if isinstance(z, str): print(x['name'], z, flush=True)
            else: Z.setdefault(i, []).append((x, z))
            if c % 10 == 9: print(time.strftime('%H:%M:%S'), c + 1, 'of', len(al), flush=True)
    for i, t in enumerate(T):
        L = Z.get(i, []); L = [(x, z) for x, z in L if -1. < z[2][0] - (x['maglim']) < 1.6]
        if not L: continue
        K = []
        for x, z in L: s1 = z[0] / np.sqrt(np.maximum(z[1], 1e-12)); q = 1.4826 * np.median(abs(s1[z[1] > 0])); K.append((z[0] / q ** 2, z[1] / q ** 2)); 
        A, B = sum(k[0] for k in K), sum(k[1] for k in K); S = np.where(B > .3 * np.median(B[B > 0]), A / np.sqrt(np.maximum(B, 1e-12)), np.nan); far = (np.hypot(E, N) > 8) & np.isfinite(S); c0 = np.median(S[far]); sc = 1.4826 * np.median(abs(S[far] - c0)); S = (S - c0) / sc; C = np.mean([x['cov'] for x, _ in L], 0); iv = np.linalg.inv(C + np.eye(2) * .09)
        def pk(e0, n0):
            dE, dN = E - e0, N - n0; k = (iv[0, 0] * dE ** 2 + 2 * iv[0, 1] * dE * dN + iv[1, 1] * dN ** 2 < 5.99) & np.isfinite(S)
            if not k.any(): return None
            j, l = np.unravel_index(np.argmax(np.where(k, S, -99)), S.shape); v = S[j - 1:j + 2, l - 1:l + 2]
            if v.shape != (3, 3) or not np.isfinite(v).all(): return None
            dx = .5 * (v[1, 0] - v[1, 2]) / (v[1, 0] - 2 * v[1, 1] + v[1, 2] - 1e-9); dy = .5 * (v[0, 1] - v[2, 1]) / (v[0, 1] - 2 * v[1, 1] + v[2, 1] - 1e-9); return float(S[j, l]), float(n[l] + np.clip(dx, -.7, .7) * G), float(n[j] + np.clip(dy, -.7, .7) * G), j, l
        z = pk(0, 0); ctl = []
        while len(ctl) < 400:
            a, b = rng.uniform(-52, 52, 2)
            if np.hypot(a, b) > 6: q = pk(a, b); ctl.append(q[0] if q else 0)
        ph = [float(b[H * 2, H * 2]) for _, b in K]; f0 = 10 ** (-.4 * (22.35 - 25)); w = np.array(ph) / max(sum(ph), 1e-12); jd = float(sum(a * x['jd'] for a, (x, _) in zip(w, L))); r = dict(night=t[0], utc=Time(jd, format='jd').iso, jd_mid=jd, listed=t[1], n=len(L), filt=''.join(sorted({x['filt'][1] for x, _ in L})), images=[x['name'] for x, _ in L], expected_r2235=f0 * math.sqrt(sum(ph)) / sc, fwhm_map=float(np.average([q[2][1] for _, q in L])), control_ge5=int(sum(c >= 5 for c in ctl)), control_max=max(ctl), at_place=float(S[H * 2, H * 2]) if np.isfinite(S[H * 2, H * 2]) else None)
        if z:
            j, l = z[3:]; h = S[max(0, j - 10):j + 11, max(0, l - 10):l + 11]; rr = np.hypot(E[max(0, j - 10):j + 11, max(0, l - 10):l + 11] - z[1], N[max(0, j - 10):j + 11, max(0, l - 10):l + 11] - z[2]); m = (h > z[0] / 2) & (rr < 4); area = m.sum() * G * G; r.update(sn=z[0], dE=z[1], dN=z[2], width=float(2 * math.sqrt(area / math.pi) / r['fwhm_map']), flux=z[0] * sc / math.sqrt(max(sum(b[j, l] for _, b in K), 1e-12)) / f0, per_image=[round(float((a / np.sqrt(np.maximum(b, 1e-12)))[j, l]), 1) for a, b in K])
        R.append(r); print(r['night'], r['utc'][:16], r['filt'], r['n'], 'exp %.1f' % r['expected_r2235'], *(['SN %.1f at %.1f dE %+.2f dN %+.2f width %.2f flux %.2f' % (r['sn'], r['at_place'] or 0, r['dE'], r['dN'], r['width'], r['flux'])] if z else ['no cover']), 'ctl', r['control_ge5'], round(r['control_max'], 1), r.get('per_image'), flush=True)
    json.dump(R, open(sys.argv[4], 'w'), indent=0, default=float)
