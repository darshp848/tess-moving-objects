"""Time test with known asteroids: place in the image (own fit of the chip to Gaia DR3, own centroid) against JPL Horizons at the header's middle time.
Positive time error: the image was taken later than the header says.  python roid.py FOLDER headers.json sky.json OUT.json KEY [KEY ...]"""
import sep; sep.set_extract_pixstack(3000000)
import sys, json, os, io, time, requests, warnings, numpy as np, sep; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from scipy.spatial import cKDTree
D, HJ, SJ, O, *K = sys.argv[1:]; H = {r['object'] + '_' + r['image']: r for r in json.load(open(HJ))}; SK = json.load(open(SJ)); UA = {'User-Agent': 'python-client'}
def req(u, **k):
    for j in range(4):
        try:
            r = requests.request('POST' if 'data' in k else 'GET', u, headers=UA, timeout=100, **k)
            if r.status_code == 200: return r
        except Exception: pass
        time.sleep(3 * 2 ** j)
def hor(n, stn, mid):
    c = f"'{n};'" if n.isdigit() else f"'DES={n};'"; jd = Time(mid).jd
    t = req('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=c, OBJ_DATA='NO', EPHEM_TYPE='OBSERVER', CENTER=f"'{stn}'", TLIST=f"'{jd - 1/96:.8f}' '{jd:.8f}' '{jd + 1/96:.8f}'", QUANTITIES="'1,9,36'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES')).text
    if '$$SOE' not in t: return None
    L = [l.split(',') for l in t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().splitlines()]; a = np.array([[float(l[3]), float(l[4])] for l in L]); return a[1], (a[2] - a[0]) / 1800, L[1][5].strip(), L[1][-3].strip()
def gaia(ra, de, r, yr):
    q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaia_dr3.gaia_source WHERE 't'=q3c_radial_query(ra,dec,{ra:.4f},{de:.4f},{r}) AND phot_g_mean_mag BETWEEN 15.5 AND 20.8 AND pmra IS NOT NULL"
    fn = f'gc/{ra:.3f}_{de:.3f}_{r}.csv'; t = open(fn).read() if os.path.exists(fn) else ''
    if t[:2] != 'ra':          # VizieR copy of Gaia DR3 at Harvard; Data Lab's server was overloaded at 02:00 UTC
        v = req('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', params={'-source': 'I/355/gaiadr3', '-c': f'{ra:.4f} {de:+.4f}', '-c.rd': r, '-out': 'RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag', 'Gmag': '15.5..20.8', '-out.max': 9999}).text
        t = 'ra,dec,pmra,pmdec,g\n' + '\n'.join(','.join(c.strip() for c in l.split('\t')) for l in v.splitlines() if l[:1].isdigit() and l.count('\t') == 4 and all(c.strip() for c in l.split('\t'))) + '\n'; open(fn, 'w').write(t)
    a = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); d = yr - 2016
    a[:, 0] += a[:, 2] * d / 3.6e6 / np.cos(np.radians(a[:, 1])); a[:, 1] += a[:, 3] * d / 3.6e6; return a
def run(k, bodies=None, part=None):
    r = H[k]; stn = r['arcs']['stn']; mid = r['middle_utc']; h = fits.open(part or f'{D}/{k}.fits'); X = [y for y in h if y.data is not None and y.data.ndim == 2]; R = []
    names = bodies or [(b[0] if b[0] not in ('-', '') else b[1]) for b in SK[k]['bodies'] if len(b) > 5 and b[5] and float(b[5]) < 21.6]
    J = {n: hor(n, stn, mid) for n in names}
    for x in X:
        w = WCS(x.header); a = x.data.astype(np.float32).copy(order='C'); a = a.astype(a.dtype.newbyteorder('=')); bad = ~np.isfinite(a) | (a == 0); a[bad] = np.nanmedian(a[~bad]); ny, nx = a.shape; F = []
        if stn == 'T14' and 'A19' in k:
            cm = np.nanmedian(a, 0); bad[:, abs(cm - np.median(cm)) > 25] = True; a[bad] = np.median(a[~bad]); a = np.ascontiguousarray(a)
        for n, j in J.items():
            if j is None: continue
            px, py = map(float, w.all_world2pix(*j[0], 0, quiet=True))
            if 25 < px < nx - 25 and 25 < py < ny - 25: F.append((n, j, px, py))
        if not F: continue
        bg = sep.Background(a, mask=bad, bw=64, bh=64); s = a - bg.back(); sc = np.hypot(*(w.pixel_scale_matrix[0])) * 3600; trail = stn == 'T14' and 'A19' in k; ob = sep.extract(s, 4., err=bg.globalrms, mask=bad, minarea=8, **(dict(filter_kernel=np.exp(-.5 * (np.arange(-20, 21)[None] ** 2 + np.arange(-20, 21)[:, None] ** 2) / 64.).astype(np.float32), deblend_cont=1.) if trail else {})); ob = ob[(ob['a'] < 40)]; rad = (4.5 if stn == 'T14' and 'A19' in k else 2.2) / sc
        def cen(x0, y0):
            for _ in range(12):
                m = np.hypot(np.arange(nx)[max(0, int(x0 - rad - 2)):int(x0 + rad + 3)][None] - x0, np.arange(ny)[max(0, int(y0 - rad - 2)):int(y0 + rad + 3)][:, None] - y0); X0, Y0 = max(0, int(x0 - rad - 2)), max(0, int(y0 - rad - 2)); c = s[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]
                if c.shape != m.shape: return None
                q = np.clip(rad - m + .5, 0, 1) * c; t = q.sum(); yy, xx = np.mgrid[:m.shape[0], :m.shape[1]]
                if t <= 0: return None
                x1, y1 = X0 + (q * xx).sum() / t, Y0 + (q * yy).sum() / t; d = np.hypot(x1 - x0, y1 - y0); x0, y0 = x1, y1
                if d < .002: break
            return x0, y0, t
        c = w.all_pix2world(nx / 2, ny / 2, 0); G = gaia(float(c[0]), float(c[1]), .2 if ny > 3000 else .06, Time(mid).jyear); gx, gy = w.all_world2pix(G[:, 0], G[:, 1], 0, quiet=True); i = (gx > 20) & (gx < nx - 20) & (gy > 20) & (gy < ny - 20); G, gx, gy = G[i], gx[i], gy[i]
        iso = cKDTree(np.c_[ob['x'], ob['y']]); P = []; Q = []
        if trail:          # the header map of these frames is off by up to 30 arcsec: first a shift from the peak of all star-catalog pairs near the asteroid, then the fit below
            i = np.hypot(gx - F[0][2], gy - F[0][3]) < 1600; G, gx, gy = G[i], gx[i], gy[i]; q = (np.c_[ob['x'], ob['y']][None] - np.c_[gx, gy][:, None]).reshape(-1, 2); q = q[(abs(q) < 400).all(1)]; best = max(q, key=lambda z: (np.hypot(*(q - z).T) < 12).sum()); n0 = int((np.hypot(*(q - best).T) < 12).sum()); S0 = np.median(q[np.hypot(*(q - best).T) < 12], 0); print('shift', S0, 'pairs', n0, 'of', len(gx)); U = np.c_[ob['x'], ob['y']]; g0 = np.array([gx, gy]).T; c0 = np.array(F[0][2:4]); B = lambda z: np.c_[np.ones(len(z)), (z - c0) / 1000]; M = np.zeros((3, 2)); M[0] = S0; tr = cKDTree(U)
            for rr in (700, 900, 1200, 1600, 1600, 1600, 1600):          # the map is stretched too: a linear map grows outward from the asteroid
                pr = g0 + B(g0) @ M; d, ii = tr.query(pr); use = (d < (22 if rr < 1600 else 9)) & (np.hypot(*(g0 - c0).T) < rr)
                if use.sum() >= 6: M = np.linalg.lstsq(B(g0[use]), (U[ii] - g0)[use], rcond=None)[0]
            print('linear map', use.sum(), 'stars, scatter px', np.std((U[ii] - g0 - B(g0) @ M)[use], 0), M.round(1).tolist()); gx, gy = (g0 + B(g0) @ M).T; z = np.array([q[2:4] for q in F]); z = z + B(z) @ M; F = [(q[0], q[1], *map(float, y)) for q, y in zip(F, z)]
        for g, u, v in zip(G, gx, gy):
            d, ii = iso.query([u, v], k=2); 
            if d[0] > (4. / sc if trail else 1.5 / sc + rad * .4) or d[1] < (1.6 if trail else 2) * rad: continue
            if ob['peak'][ii[0]] > (.5 * 60000 if ny > 3000 else 40000): continue
            z = cen(ob['x'][ii[0]], ob['y'][ii[0]])
            if z and z[2] > 15 * bg.globalrms * np.sqrt(np.pi) * rad: P.append(z[:2]); Q.append(g[:2])
        P, Q = np.array(P), np.array(Q); print(k, x.name, 'objects', len(ob), 'Gaia', len(G), 'used', len(P))
        if len(P) < 4: continue
        def tan(ra, de):
            a0, d0, ra, de = map(np.radians, (c[0], c[1], ra, de)); q = np.sin(d0) * np.sin(de) + np.cos(d0) * np.cos(de) * np.cos(ra - a0); return np.array([np.cos(de) * np.sin(ra - a0), np.cos(d0) * np.sin(de) - np.sin(d0) * np.cos(de) * np.cos(ra - a0)]) / q * 206264.806
        for n, j, px, py in F:
            z = np.array(tan(Q[:, 0], Q[:, 1])).T; pw = np.array(tan(*w.all_pix2world(P[:, 0], P[:, 1], 0))).T; near = np.argsort(np.hypot(*(P - [px, py]).T))[:40]; e = (z - pw)[near]; u = (P[near] - [px, py]) / 1000; good = np.ones(len(e), bool); deg = len(e) > 14; A = np.c_[np.ones(len(e)), u] if deg else np.ones((len(e), 1))
            for _ in range(6):
                co = np.linalg.lstsq(A[good], e[good], rcond=None)[0]; res = e - A @ co; sg = 1.4826 * np.median(abs(res[good]), 0) + .003; good = (abs(res) < 3 * sg).all(1)
            q = cen(px, py)
            if q is None: continue
            dd, ii = iso.query([q[0], q[1]]); v = np.array([j[1][0] * np.cos(np.radians(j[0][1])), j[1][1]]) * 3600; sp = np.hypot(*v); m = np.array(tan(*w.all_pix2world(q[0], q[1], 0))) + np.r_[1, 0, 0][:A.shape[1]] @ co - tan(*j[0]); s0 = bg.globalrms * np.sqrt(np.pi) * rad; sn = q[2] / s0; er = np.hypot(1.0 / max(sn, 1), sg.mean() / np.sqrt(good.sum()))
            o = dict(body=n, V=j[2], jpl_3sigma=j[3], pix=[round(px), round(py)], stars=int(good.sum()), star_scatter=[round(float(b), 3) for b in sg], sn=round(float(sn), 1), miss_E_N=[round(float(b), 3) for b in m], along=round(float(m @ v / sp), 3), across=round(float((m[0] * v[1] - m[1] * v[0]) / sp), 3), speed_arcsec_per_s=round(float(sp), 5), time_error_s=round(float(m @ v / sp ** 2), 1), rough_err_s=round(float(er / sp), 1), detected=bool(dd < 5), widths=[round(float(b), 1) for b in (ob['a'][ii], ob['b'][ii])]); R.append(o); print(k, o, flush=True)
    return R
if __name__ == '__main__':
    out = json.load(open(O)) if os.path.exists(O) else {}
    for k in K:
        k, *f = k.split('@'); n = f[0].split(',') if f and f[0] else None; r = run(k, n, f[1] if len(f) > 1 else None); out = json.load(open(O)) if os.path.exists(O) else {}; out.setdefault(k, []).extend(r); json.dump(out, open(O, 'w'), indent=1)
