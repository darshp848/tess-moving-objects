"""Pan-STARRS warps (single exposures) and masks around the predicted place of an orbit. python ps1get2.py ORBIT.json NIGHTS.json DIR [filters]   NIGHTS from ps1det.py"""
import sys, json, os, time, requests, numpy as np, eph, ls1, places
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
o = json.load(open(sys.argv[1])); D = json.load(open(sys.argv[2])); d = sys.argv[3]; FL = sys.argv[4] if len(sys.argv) > 4 else 'griz'; os.makedirs(d, exist_ok=True); X = [(a + 2400000.5, f, n['night']) for n in D for a, f in n['exposures'] if f in FL]; P = places.places(o, [(j, 'F51') for j, _, _ in X], n=100)
def lst(n): p = next(q for q, x in zip(P, X) if x[2] == n); r = ls1.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', dict(ra=f"{p['ra']:.5f}", dec=f"{p['dec']:.5f}", type='warp', filters=FL)).text.splitlines(); h = r[0].split(); return [dict(zip(h, x.split())) for x in r[1:]]
with ThreadPoolExecutor(4) as ex: W = [w for L in ex.map(lst, sorted({x[2] for x in X})) for w in L]
J = []; seen = set()
for (j, f, n), p in zip(X, P):
    for w in W:
        if w['filter'] == f and abs(float(w['mjd']) + 2400000.5 - j) < 1e-4 and np.hypot(float(w['ra']) - p['ra'], float(w['dec']) - p['dec']) < .1 and w['shortname'] not in seen: seen.add(w['shortname']); J.append(dict(name=w['shortname'], file=w['filename'], jd=j, filt=f, night=n, ra=p['ra'], dec=p['dec']))
print('exposures', len(X), 'warps', len(J), flush=True); json.dump(J, open(d + '/list.json', 'w'), indent=0); t0 = time.time()
def g(a):
    e, ty = a; fn = d + '/' + e['name'].replace('.fits', ('.mask' if ty else '') + '.cut.fits')
    if os.path.exists(fn): return 1
    u = 'https://ps1images.stsci.edu' + e['file'].replace('.fits', '.mask.fits' if ty else '.fits'); err = None
    for k in range(4):
        try:
            r = requests.get(u, timeout=(15, 120)); tmp = fn + '.tmp'
            if r.status_code != 200: err = r.status_code; time.sleep(2); continue
            open(tmp, 'wb').write(r.content); H = fits.open(tmp); q = H[1 if H[0].header.get('NAXIS', 0) == 0 else 0]; h = q.header; x, y = WCS(h).all_world2pix(e['ra'], e['dec'], 0); x0, y0 = max(0, int(x) - 1000), max(0, int(y) - 1000); c = q.data[y0:y0 + 2000, x0:x0 + 2000]; h = h.copy(); h['CRPIX1'] -= x0; h['CRPIX2'] -= y0
            fits.PrimaryHDU(np.asarray(c, dtype=np.int32 if ty else np.float32), h).writeto(fn, overwrite=True); H.close(); os.remove(tmp); return 1
        except Exception as x: err = type(x).__name__ + str(x)[:80]
        time.sleep(2)
    print(fn, err, flush=True); return 0
if __name__ == '__main__':
    Q = [(e, t) for e in J for t in (0, 1)]; n = 0
    with ThreadPoolExecutor(4) as ex:
        for i, r in enumerate(ex.map(g, Q)):
            n += r
            if i % 20 == 19: print(i + 1, n, len(Q), round(time.time() - t0), flush=True)
    print('done', n, len(Q), flush=True)
