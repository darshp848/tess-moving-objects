"""Reviewer's own ZTF stacking, part 1: fetch difference-image cutouts at the place predicted by orbit B and
turn each into matched-filter numerator/denominator maps sampled on a grid that moves with the object."""
import json, numpy as np, orb, io, time, sys, os, collections, warnings, net
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates, binary_dilation
from scipy.signal import fftconvolve
warnings.simplefilter('ignore')
HALF, STEP = 40., 0.5; G = np.arange(-HALF, HALF + .01, STEP)   # arcsec, east and north offsets
B = json.load(open('orbitB.json')); f = orb.integrate(np.array(B['state']), B['epoch_jd_tdb'], 2458150., 2461500.)
used = {k[2:].replace('_sciimg.fits', '') for k in np.load('/home/user/runs/p2/cut.npz').keys() if k.startswith('m_')}
R = json.load(open('ztf_rows.json'))['rows']
for x in R:
    x['name'] = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}"; x['used'] = x['name'] in used
    x['jd'] = float(x['obsjd']) + float(x['exptime']) / 2 / 86400; x['night'] = int(float(x['obsjd']) - 0.2)   # Palomar night
R = [x for x in R if x['filtercode'] in ('zg', 'zr') and float(x['maglimit']) > 20.0 and float(x['seeing']) < 3.5]
# cap: at most 4 per night and filter, separately for used and unused images, deepest first
grp = collections.defaultdict(list)
for x in R: grp[(x['night'], x['filtercode'], x['used'])].append(x)
R = [x for g in grp.values() for x in sorted(g, key=lambda q: -float(q['maglimit']))[:4]]
R.sort(key=lambda x: x['jd']); jd = np.array([x['jd'] for x in R]); ra, de, _ = orb.radec(f, jd, 'I41')
for x, a, d in zip(R, ra, de): x['pra'] = float(a); x['pdec'] = float(d)
json.dump(R, open('ztf_sel.json', 'w')); print('selected', len(R), 'used', sum(x['used'] for x in R), flush=True)
if len(sys.argv) > 1 and sys.argv[1] == 'list': sys.exit()
os.makedirs('ztf_maps', exist_ok=True); H = {'User-Agent': 'research-client/1.0'}
def one(x):
    fn = f"ztf_maps/{x['name']}.npz"
    if os.path.exists(fn): return 'have'
    ffd = x['filefracday']; url = f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ffd[:4]}/{ffd[4:8]}/{ffd[8:]}/{x['name']}_scimrefdiffimg.fits.fz"
    code, b = net.get(url, dict(center=f"{x['pra']:.6f},{x['pdec']:.6f}", size='170arcsec', gzip='false'), timeout=25)
    if code != 200 or b[:6] != b'SIMPLE': b = None
    if b is None: return 'fail'
    try:
        h = fits.open(io.BytesIO(b))[-1]; d = h.data.astype('f8'); hd = h.header
        if d.shape[0] < 150 or d.shape[1] < 150 or np.isnan(d).mean() > .2: np.savez(fn, bad=1); return 'bad'
        nan = ~np.isfinite(d); d[nan] = 0; d -= np.median(d[~nan]); sig = 1.4826 * np.median(np.abs(d[~nan]))
        fw = float(hd.get('SEEING', x['seeing'])) / 1.012; s = fw / 2.3548; k = int(4 * s) + 1; yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; P = np.exp(-(xx**2 + yy**2) / 2 / s**2); P /= P.sum()
        psi = fftconvolve(d, P[::-1, ::-1], 'same') / sig**2; phi = fftconvolve((~nan).astype('f8'), P[::-1, ::-1]**2, 'same') / sig**2
        sn = psi / np.sqrt(np.maximum(phi, 1e-30)); n = 1.4826 * np.median(np.abs(sn - np.median(sn)))
        if not (0.6 < n < 2.0): np.savez(fn, bad=2, n=n); return 'bad'
        m = binary_dilation((np.abs(sn) > 5 * n) | nan, iterations=2); psi[m] = 0; phi[m] = 0
        c = 10**(-0.4 * (hd['MAGZP'] - 25.)); A = psi / c / n**2; Bm = phi / c**2 / n**2
        w = WCS(hd); cd = np.cos(np.radians(x['pdec'])); E, N = np.meshgrid(G, G)
        px, py = w.all_world2pix(x['pra'] + E / 3600 / cd, x['pdec'] + N / 3600, 0)
        a = map_coordinates(A, [py, px], order=1, cval=0); bb = map_coordinates(Bm, [py, px], order=1, cval=0)
        mk = map_coordinates(m.astype('f4'), [py, px], order=1, cval=1) > 0.01; a[mk] = 0; bb[mk] = 0
        np.savez(fn, A=a.astype('f4'), B=bb.astype('f4'), n=n, seeing=fw * 1.012, zp=hd['MAGZP'], sig=sig); return 'ok'
    except Exception as e: return 'err ' + repr(e)[:80]
t0 = time.time(); c = collections.Counter()
R2 = sorted(R, key=lambda x: (x['used'], x['jd']))
with ThreadPoolExecutor(4) as p:
    for i, s in enumerate(p.map(one, R2)):
        c[s.split()[0]] += 1
        if s.startswith('err'): print(s, flush=True)
        if i % 50 == 0: print(i, len(R), dict(c), round(time.time() - t0), flush=True)
print('finished', dict(c))
