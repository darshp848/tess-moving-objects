"""Moving point source in single MegaCam images near predicted places. Sources of every image (sep), places tied to Gaia DR3, fixed stars out by Pan-STARRS and by the other images.
cfht_look.py PRED.json DIR OUT.json MAG OBS OBS ... : lists every source inside 3 sigma that is not fixed, pairs with the predicted shift, and the same test in moved ellipses."""
import sys, os, json, csv, io, requests, numpy as np, sep, warnings; from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree; from scipy.optimize import least_squares
warnings.filterwarnings('ignore'); pf, DD, out, MAG = sys.argv[1:5]; MAG = float(MAG); P = {e['obs']: e for e in json.load(open(pf))}; I = []; NM = float(os.environ.get('NSIG', 3)); SNMIN = float(os.environ.get('SN', 5)); PX = float(os.environ.get('PIX', .186)); TOL = float(os.environ.get('TOL', .25)); GAIN = float(os.environ.get('GAIN', 1.6)); SPAN = float(os.environ.get('SPAN', 240))
def viz(cat, cols, ra, de, r, extra=''):
    import time, hashlib; cf = os.environ['OPEN_WORK'] + '/viz_' + hashlib.md5(f'{cat}{cols}{ra:.3f}{de:.3f}{r}'.encode()).hexdigest()[:12] + '.npy'
    if os.path.exists(cf): return np.load(cf)
    for k in range(9):
        try: t = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={cat}&-c={ra:.5f}{de:+.5f}&-c.rm={r}&-out={cols}&-out.max=60000{extra}', timeout=60).text
        except requests.RequestException as x: print('catalogue', cat, type(x).__name__, flush=True); time.sleep(3); continue
        L = []
        for l in t.splitlines():
            try: L.append([float(v) if v.strip() else np.nan for v in l.split('\t')])
            except ValueError: pass
        n = len(cols.split(',')); L = [q for q in L if len(q) == n]
        if len(L) > 5: np.save(cf, np.array(L)); return np.array(L)
        print('catalogue', cat, 'empty', t[:0], flush=True); time.sleep(4)
    raise SystemExit('no catalogue ' + cat)
e0 = P[sys.argv[5]]; c0 = np.cos(np.radians(e0['dec'])); G = viz('I/355/gaiadr3', 'RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag', e0['ra'], e0['dec'], 8, '&Gmag=%3C20.8'); PS = viz('II/349/ps1', 'RAJ2000,DEJ2000,rmag,imag,gmag,zmag', e0['ra'], e0['dec'], 8); print('Gaia', len(G), 'Pan-STARRS', len(PS)); G = np.nan_to_num(G)
def fit(a, b, rms, x, y, n=9, s=None):
    i, j = int(round(x)), int(round(y))
    if not (n <= i < a.shape[1] - n and n <= j < a.shape[0] - n) or b[j - 3:j + 4, i - 3:i + 4].any(): return None
    q = a[j - n:j + n + 1, i - n:i + n + 1]; ok = ~b[j - n:j + n + 1, i - n:i + n + 1]; v, u = np.mgrid[-n:n + 1, -n:n + 1]; w = np.sqrt(rms ** 2 + np.clip(q, 0, None) / GAIN)
    f = lambda p: ((p[0] * np.exp(-((u - p[1]) ** 2 / p[3] ** 2 + (v - p[2]) ** 2 / p[4] ** 2) / 2) + p[5] - q) / w)[ok]; r = least_squares(f, [max(q[n, n], rms), x - i, y - j, 1.7, 1.7, 0], bounds=([0, -4, -4, .5, .5, -np.inf], [np.inf, 4, 4, 12, 12, np.inf]), max_nfev=80); c = np.linalg.pinv(r.jac.T @ r.jac); p = r.x; return dict(x=i + p[1], y=j + p[2], sig=float(np.sqrt(p[3] * p[4])), ratio=float(max(p[3:5]) / min(p[3:5])), flux=float(2 * np.pi * p[0] * p[3] * p[4]), sn=float(p[0] / np.sqrt(c[0, 0])), ex=float(np.sqrt(c[1, 1])), ey=float(np.sqrt(c[2, 2])))
for k in sys.argv[5:]:
    e = P[k]; H = fits.open(f'{DD}/{k}.fits')
    for h in H[1:]:
        w = WCS(h.header); a = h.data.astype(np.float32).copy(order='C'); ny, nx = a.shape; b = ~np.isfinite(a) | (a <= 0) | (a > 60000); X, Y = w.all_world2pix(e['ra'], e['dec'], 0)
        bk = sep.Background(a, mask=b, bw=64, bh=64); d = a - bk.back(); d[b] = 0; rms = bk.globalrms; S = sep.extract(d, 1.4, err=rms, mask=b, minarea=5, filter_kernel=np.outer([1, 2, 3, 2, 1], [1, 2, 3, 2, 1]).astype(np.float32)); yr = (e['mjd'] - 57388) / 365.25; gx, gy = w.all_world2pix(G[:, 0] + G[:, 2] * yr / 3.6e6 / c0, G[:, 1] + G[:, 3] * yr / 3.6e6, 0); m = (gx > 15) & (gx < nx - 15) & (gy > 15) & (gy < ny - 15)
        if m.sum() < 6 or not len(S): print(k, h.name, 'too few stars', m.sum()); continue
        T = cKDTree(np.c_[S['x'], S['y']]); dx, dy = 0., 0.; L = np.array([[S['x'][j] - x, S['y'][j] - y] for x, y in zip(gx[m], gy[m]) for j in T.query_ball_point([x, y], 25)]);
        if not len(L): continue
        n_ = [((abs(L - q) < 2).all(1)).sum() for q in L]; q = L[int(np.argmax(n_))]; dx, dy = np.median(L[(abs(L - q) < 2).all(1)], 0); R = []
        for x, y, g in zip(gx[m] + dx, gy[m] + dy, G[m, 4]):
            f = fit(d, b, rms, x, y)
            if f and f['sn'] > 30 and np.hypot(f['x'] - x, f['y'] - y) < 3 and g > 17: R.append((f['x'], f['y'], f['x'] - x + dx, f['y'] - y + dy, f['sig'], g))
        R = np.array(R)
        if len(R) < 5: print(k, h.name, 'few good stars', len(R)); continue
        s0 = np.median(R[:, 4]); A = np.c_[np.ones(len(R)), R[:, 0] / 1000, R[:, 1] / 1000]; u = np.ones(len(R), bool)
        for _ in range(5): B = np.linalg.lstsq(A[u], R[u, 2:4], rcond=None)[0]; r = R[:, 2:4] - A @ B; sc = 1.4826 * np.median(abs(r[u]), 0) + .01; u = (abs(r) < 3 * sc).all(1)
        def sky(x, y, w=w, B=B): o = np.array([1, x / 1000, y / 1000]) @ B; return [float(v) for v in w.all_pix2world(x - o[0], y - o[1], 0)]
        def pix(ra, de, w=w, B=B): x, y = [float(v) for v in w.all_world2pix(ra, de, 0)]; o = np.array([1, x / 1000, y / 1000]) @ B; return x + o[0], y + o[1]
        # zero point against Pan-STARRS r
        px, py = w.all_world2pix(PS[:, 0], PS[:, 1], 0); bnd = {'i.MP9703': 3, 'g': 4, 'z': 5}.get(e['band'], 2); z = []
        for x, y, mg in zip(px, py, PS[:, bnd]):
            if 18 < mg < 20.5 and 15 < x < nx - 15 and 15 < y < ny - 15:
                o = np.array([1, x / 1000, y / 1000]) @ B; f = fit(d, b, rms, x + o[0], y + o[1])
                if f and abs(f['sig'] / s0 - 1) < .2: z.append(mg + 2.5 * np.log10(f['flux']))
        zp = float(np.median(z)); lim = zp - 2.5 * np.log10(5 * rms * np.sqrt(4 * np.pi) * s0); I.append(dict(obs=k, ccd=h.name, d=d, b=b, rms=rms, s0=s0, sky=sky, pix=pix, zp=zp, lim=lim, S=S, e=e, tie=(sc * PX / np.sqrt(u.sum())).tolist(), nst=int(u.sum()), n=(nx, ny))); x, y = pix(e['ra'], e['dec']); print(k, h.name, 'stars', len(R), 'tie %.2f %.2f px' % (dx, dy), 'scatter', (sc * PX).round(3), 'seeing %.2f"' % (s0 * 2.355 * PX), 'zp %.2f' % zp, 'limit %.2f' % lim, 'place on chip', round(x), round(y), (nx, ny), 'bad' if not (0 < x < nx and 0 < y < ny) or b[int(np.clip(y, 0, ny - 1)), int(np.clip(x, 0, nx - 1))] else '')
pst = cKDTree(np.c_[PS[:, 0] * c0, PS[:, 1]] * 3600); pok = np.nanmin(PS[:, 2:], 1) if len(PS) else 0
def cands(i, ra, de, sg, pa, full=False):
    """moving-source candidates inside the ellipse"""
    o = []; x, y = i['pix'](ra, de); r = NM * sg[0] / PX + 5; S = i['S']
    for j in np.where(np.hypot(S['x'] - x, S['y'] - y) < r)[0]:
        f = fit(i['d'], i['b'], i['rms'], S['x'][j], S['y'][j])
        if not f or f['sn'] < SNMIN or np.hypot(f['x'] - S['x'][j], f['y'] - S['y'][j]) > 4: continue
        a, dd = i['sky'](f['x'], f['y']); E, N = (a - ra) * c0 * 3600, (dd - de) * 3600; l, s = E * np.sin(pa) + N * np.cos(pa), E * np.cos(pa) - N * np.sin(pa); chi = (l / np.hypot(sg[0], .2)) ** 2 + (s / np.hypot(sg[1], .2)) ** 2
        if chi > NM ** 2: continue
        q, z = pst.query([a * c0 * 3600, dd * 3600]); fixed = q < .7; m = i['zp'] - 2.5 * np.log10(f['flux']); o.append(dict(obs=i['obs'], ccd=i['ccd'], ra=a, dec=dd, E=round(E, 2), N=round(N, 2), nsig=round(float(np.sqrt(chi)), 2), sn=round(f['sn'], 1), mag=round(m, 2), width=round(f['sig'] / i['s0'], 2), ratio=round(f['ratio'], 2), ps1=round(float(q), 1), err=[round(float(np.hypot(max(f['ex'], f['ey']) * PX, max(i['tie']))), 3)] , ok=bool(not fixed and .7 <= f['sig'] / i['s0'] <= 1.4 and abs(m - MAG) <= 1)))
    return o
def angle(e):
    return np.radians(e.get('pa', 0))
if __name__ == '__main__':
    R = {}; 
    for i in I: R[i['obs'] + i['ccd']] = c = cands(i, i['e']['ra'], i['e']['dec'], i['e']['sig'], angle(i['e'])); print('==', i['obs'], i['ccd']); [print('   ', q) for q in c]
    J = [i for i in I if 0 < i['pix'](i['e']['ra'], i['e']['dec'])[0] < i['n'][0] and 0 < i['pix'](i['e']['ra'], i['e']['dec'])[1] < i['n'][1]]
    def pairs(dE=0., dN=0.):
        C = [[q for q in cands(i, i['e']['ra'] + dE / 3600 / c0, i['e']['dec'] + dN / 3600, i['e']['sig'], angle(i['e'])) if q['ok']] for i in J]; o = []
        for a in C[0] if C else []:
            t = [a]
            for c in C[1:]:
                m = [q for q in c if np.hypot(q['E'] - a['E'], q['N'] - a['N']) < TOL]
                if m: t.append(m[0])
            if len(t) >= min(len(J), max(2, len(J) - 1)): o.append(t)
        return o
    T = pairs(); print('CHAINS at the true place', len(T)); [print('   ', [(q['obs'], round(q['ra'], 6), round(q['dec'], 6), q['sn'], q['mag'], q['E'], q['N'], q['width']) for q in t]) for t in T]; rng = np.random.default_rng(1); n = h_ = 0
    while n < int(os.environ.get('NMOV', 300)) and len(J) > 0:
        dE, dN = rng.uniform(-SPAN, SPAN, 2); pa = angle(J[0]['e']); sg = J[0]['e']['sig']
        if ((dE * np.sin(pa) + dN * np.cos(pa)) / (6 * sg[0] + 6)) ** 2 + ((dE * np.cos(pa) - dN * np.sin(pa)) / (6 * sg[1] + 3)) ** 2 < 1: continue
        if not all(20 < i['pix'](i['e']['ra'] + dE / 3600 / c0, i['e']['dec'] + dN / 3600)[0] < i['n'][0] - 20 and 20 < i['pix'](i['e']['ra'] + dE / 3600 / c0, i['e']['dec'] + dN / 3600)[1] < i['n'][1] - 20 for i in J): 
            h_ += 1
            if h_ > 5000: break
            continue
        q = pairs(dE, dN); n += 1; R.setdefault('moved', []).append(len(q))
    print('moved ellipses with a chain', sum(v > 0 for v in R.get('moved', [])), 'of', n); R['chains'] = T; json.dump(R, open(out, 'w'), indent=1, default=float)
