"""Download ZTF difference-image cutouts and PSFs for the list, matched-filter them, save psi/phi with the WCS header.
Resumable. At most 3 requests at a time here (the list job uses 4)."""
import json, io, os, sys, time, re, numpy as np, requests, eph
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from scipy.signal import fftconvolve
from scipy.ndimage import binary_dilation
W = '/home/user/work-r/peak2/'; os.makedirs(W + 'cut', exist_ok=True)
J = json.load(open('/home/user/tess-moving-objects/review/peak2/orbit_theirs.json'))
O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2457700, 2461900)
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
SH = {'on': 0., 'yr-1': 365.25, 'yr+1': -365.25}      # date whose place is used = image date + SH
SIZE = {'on': 500, 'yr-1': 150, 'yr+1': 150}


class Down(Exception): pass


def get(url, **kw):
    for i in range(3):
        try:
            r = S.get(url, timeout=(10, 30), **kw)
            if r.status_code == 200: return r.content
            if r.status_code in (400, 404, 500): return None        # 500: the place is outside this image
        except requests.RequestException: pass
        time.sleep(1 + i)
    raise Down(url)            # no answer: do NOT record the image as missing (IRSA timed out on 24 Dec 2026 from about 14:30 UTC)


def one(x):
    try: return one_(x)
    except Down: return x['set'] + '_' + x['name'], 'noanswer'


def one_(x):
    key = x['set'] + '_' + x['name']; fn = W + 'cut/' + key + '.npz'
    if os.path.exists(fn): return key, 'have'
    tmid = x['obsjd'] + (0.5 + x['exptime'] / 2) / 86400
    tdb, ob = eph.observer(np.array([tmid + SH[x['set']]])); ra, de, _ = O.seen(tdb, ob); ra, de = float(ra[0]), float(de[0])
    m = re.match(r'ztf_(\d{4})(\d{4})(\d{6})_', x['name'])
    base = 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s' % (m[1], m[2], m[3], x['name'])
    c = get(base + '_scimrefdiffimg.fits.fz', params=dict(center=f'{ra:.6f},{de:.6f}', size=f"{SIZE[x['set']]}arcsec", gzip='false'))
    if c is None: np.savez(fn, fail='nodiff'); return key, 'nodiff'
    p = get(base + '_diffimgpsf.fits')
    if p is None: np.savez(fn, fail='nopsf'); return key, 'nopsf'
    try:
        h = next(q for q in fits.open(io.BytesIO(c)) if q.data is not None and q.data.ndim == 2)
        d = h.data.astype('f8'); psf = fits.open(io.BytesIO(p))[0].data.astype('f8'); psf = psf / psf.sum()
    except Exception as e:
        np.savez(fn, fail='read'); return key, 'read'
    fin = np.isfinite(d)
    if d.size < 400 or fin.mean() < .5: np.savez(fn, fail='blank'); return key, 'blank'
    med = np.median(d[fin]); sd = 1.4826 * np.median(abs(d[fin] - med))
    if not sd > 0: np.savez(fn, fail='flat'); return key, 'flat'
    bad = ~fin | (abs(d - med) > 10 * sd); bad = binary_dilation(bad, iterations=2)
    w = np.where(bad, 0., 1 / sd**2); dd = np.where(bad, 0., d - med)
    s = 10 ** (.4 * (h.header['MAGZP'] - 25.)); k = psf[::-1, ::-1]       # image DN per unit flux at zero point 25
    psi = s * fftconvolve(dd * w, k, 'same'); phi = s * s * np.clip(fftconvolve(w, k * k, 'same'), 0, None)
    ok = phi > .5 * np.median(phi[~bad]) if (~bad).any() else phi > 0
    sn = psi[ok] / np.sqrt(phi[ok]); n = 1.4826 * np.median(abs(sn - np.median(sn)))
    psi[~ok] = 0; phi[~ok] = 0
    np.savez(fn, psi=(psi / n**2).astype('f4'), phi=(phi / n**2).astype('f4'), hdr=h.header.tostring(sep='\n'), n=n, sd=sd, med=med,
             tmid=tmid, ra0=ra, de0=de, magzp=h.header['MAGZP'], badfrac=bad.mean(), seeing=h.header.get('SEEING', np.nan))
    return key, 'ok'


done = set()
while True:
    fin = os.path.exists(W + 'list.done')
    try: L = json.load(open(W + 'list.json'))
    except ValueError: time.sleep(2); continue
    todo = [x for x in L if x['set'] in os.environ.get('DL_SETS', 'on,yr-1,yr+1').split(',') and x['filt'] in ('zg', 'zr') and x['infobits'] < 2**25 and x['maglim'] >= 19.5 and x['set'] + '_' + x['name'] not in done]
    todo.sort(key=lambda x: (x['set'] != 'on', -x['maglim']))        # deepest first: the archive is slow today (see rules.txt)
    t0 = time.time(); c = {}
    with ThreadPoolExecutor(int(os.environ.get('DL_THREADS', 3))) as ex:
        for i, (key, st) in enumerate(ex.map(one, todo)):
            c[st] = c.get(st, 0) + 1
            if st != 'noanswer': done.add(key)
            if c.get('noanswer', 0) >= 30 and c.get('ok', 0) == 0: print('archive does not answer, stopping this pass', flush=True); os._exit(3)
            if i % 50 == 0: print(time.strftime('%H:%M:%S'), i, len(todo), c, flush=True)
    print(time.strftime('%H:%M:%S'), 'pass done', len(todo), c, flush=True)
    if fin: break
    time.sleep(30)
print('all done', len(done))
