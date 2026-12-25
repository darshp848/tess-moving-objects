"""Time test of the SDSS frames: known asteroids against JPL Horizons (station 645), tie to Gaia DR3. Time formula of p4-1:
UTC = TAI(header, first row) - 32 s + row x 0.02633 s - 26.95 s.   time_measure.py RUN CAMCOL VMAX OUT.json   (env S; frames in S/ast)"""
import os, sys, json, io, re, time, numpy as np, warnings; warnings.filterwarnings('ignore')
import requests, tie; from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; run, cc, vmax, of = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; H = {'User-Agent': 'astro-research-client/1.0'}; os.makedirs(S + '/hz', exist_ok=True)
A = [a for a in json.load(open(f'{S}/w/ast_{run}.json')) if a['V'] < vmax and a['num'] != '-' and 25 < a['y'] < 1460 and 25 < a['x'] < 2020]
def ask(f):
    for k in range(6):
        try: return f()
        except Exception as x: e = x; time.sleep(3 + 3 * k)
    print('failed', repr(e)[:120], flush=True)
def gaia(n, w):
    f = f'{S}/gaia/fld_{n}.npy'
    if os.path.exists(f): return np.load(f)
    c = w.wcs_pix2world([[0, 0], [2048, 0], [0, 1489], [2048, 1489]], 0); lo, hi = c.min(0) - .02, c.max(0) + .02
    def q():
        t = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=f'SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE ra BETWEEN {lo[0]:.5f} AND {hi[0]:.5f} AND dec BETWEEN {lo[1]:.5f} AND {hi[1]:.5f} AND phot_g_mean_mag BETWEEN 15 AND 20.8 AND pmra IS NOT NULL'), headers=H, timeout=90).text; G = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); assert G.ndim == 2 and G.shape[1] == 5; return G
    G = ask(q)
    if G is not None: np.save(f, G)
    return G
def horizons(num, jd):
    """RA, Dec (astrometric, deg) and 3-sigma error of the prediction at jd - 60 s, jd, jd + 60 s (UT)"""
    f = f'{S}/hz/{num}_{jd:.6f}.txt'
    if os.path.exists(f): t = open(f).read()
    else:
        def q():
            r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params={'format': 'text', 'COMMAND': f"'{num};'", 'OBJ_DATA': "'NO'", 'EPHEM_TYPE': "'OBSERVER'", 'CENTER': "'645@399'", 'TLIST': "'" + ' '.join('%.8f' % (jd + d / 86400) for d in (-60, 0, 60)) + "'", 'TIME_TYPE': "'UT'", 'QUANTITIES': "'1,9,36'", 'ANG_FORMAT': "'DEG'", 'EXTRA_PREC': "'YES'", 'CSV_FORMAT': "'YES'"}, headers=H, timeout=60); assert '$$SOE' in r.text, r.text[:200]; return r.text
        t = ask(q)
        if t is None: return None
        open(f, 'w').write(t)
    L = [[z.strip() for z in l.split(',')] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; hd = [z.strip() for z in t.split('$$SOE')[0].strip().split('\n')[-2].split(',')]; i = next(k for k, z in enumerate(hd) if z.startswith('R.A.')); e = next(k for k, z in enumerate(hd) if 'RA_3sig' in z); m = next((k for k, z in enumerate(hd) if 'APmag' in z), None); fl = lambda z: float(z) if re.match(r'^-?[\d.]+$', z) else None
    return dict(ra=[float(l[i]) for l in L], de=[float(l[i + 1]) for l in L], s3=[fl(L[1][e]), fl(L[1][e + 1])], V=fl(L[1][m]) if m else None, n=len(L))
def load(n):
    x = fits.open(f'{S}/ast/sdss-{n}.fits')[0]; h = x.header; w = WCS(h); G = gaia(n.rsplit('-', 1)[0], w); k = 1 / float(h['NMGY']); d = x.data * k; zp = 22.5 + 2.5 * np.log10(k) - 2.5 * np.log10(53.9); C = tie.make(n, d, ~np.isfinite(d), w, 53.9, h['TAI'] / 86400 - 32 / 86400, zp - .1, .396, 4.8, 1, 40, G); C.tai = float(h['TAI']); return C
def one(a):
    out = []
    for b in 'rgi':
        n = f"{run}-{cc}-{a['field']}-{b}"
        if not os.path.exists(f'{S}/ast/sdss-{n}.fits'): continue
        try:
            C = load(n); t = lambda y: 2400000.5 + (C.tai - 32 + y * .02633 - 26.95) / 86400; p = horizons(a['num'], t(a['y']))
            if p is None: continue
            x, y = C.pix([p['ra'][1]], [p['de'][1]])[0]; ny, nx = C.a.shape
            if not (20 < x < nx - 20 and 20 < y < ny - 20): continue
            i, j = int(round(x)), int(round(y)); r = 8; Z = np.nan_to_num(C.sn[j - r:j + r + 1, i - r:i + r + 1], nan=-9); u = np.unravel_index(Z.argmax(), Z.shape); m = tie.measure(C, i + u[1] - r, j + u[0] - r, b)
            if not m: continue
            jd = t(m['y']); q = horizons(a['num'], jd); c = np.cos(np.radians(q['de'][1])); v = np.array([(q['ra'][2] - q['ra'][0]) * c, q['de'][2] - q['de'][0]]) * 3600 / 120; o = np.array([(m['ra'] - q['ra'][1]) * c, m['dec'] - q['de'][1]]) * 3600; sp = np.hypot(*v); al, cr = o @ v / sp, (o[1] * v[0] - o[0] * v[1]) / sp; gx = C.pix(C.G_[:, 0], C.G_[:, 1]); near = float(np.hypot(*(gx - [m['x'], m['y']]).T).min() * .396)
            out.append(dict(num=a['num'], name=a['name'], frame=n, x=m['x'], y=m['y'], utc_jd=jd, sn=m['sn'], mag=m['mag'], V=q['V'], width=m['width'], ratio=m['ratio'], ra=m['ra'], dec=m['dec'], jpl=[q['ra'][1], q['de'][1]], jpl_3sigma=q['s3'], offset_EN=o.tolist(), rate_arcsec_per_s=float(sp), rate_EN=v.tolist(), along=float(al), across=float(cr), seconds=float(al / sp), rms=m['rms'], gaia_scatter=C.s.tolist(), n_gaia=C.nt, nearest_gaia_arcsec=near))
        except Exception as e: out.append(dict(num=a['num'], frame=n, error=repr(e)[:150]))
    return out
if __name__ == '__main__':
    R = []
    for a in A:
        for q in one(a): R.append(q); print(q['num'], q['frame'], q.get('error') or 'S/N %.0f V %.1f off %.2f %.2f along %.3f across %.3f sec %.1f err %.3f jpl3s %s w %.2f %.2f gaia %.1f n %d' % (q['sn'], q['V'] or 0, *q['offset_EN'], q['along'], q['across'], q['seconds'], q['rms'][0], q['jpl_3sigma'], q['width'], q['ratio'], q['nearest_gaia_arcsec'], q['n_gaia']), flush=True)
        json.dump(R, open(of, 'w'), indent=1)
