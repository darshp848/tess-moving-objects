"""Time check on any chip of an exposure: chips from the Legacy tables, asteroids from ast_names.py run on the whole field, exact places from Horizons. Writes /tmp/w/q/ast_chips.json: exposure -> [(chip, asteroid, ra, dec, V)]. usage: ast_chips.py ID ..."""
import sys, json, gzip, os, numpy as np, urllib.request, urllib.parse, time; from astropy.time import Time; from astropy.wcs import WCS; from astropy.io import fits
V = json.load(open('/tmp/w/m/view.json')); ids = sys.argv[1:]; NM = json.load(open('/tmp/w/q/ast_names.json')); exp = {int(i.split('-')[1]): i for i in ids}; CH = {}; cf = '/tmp/w/q/chips_exp.json'
if not os.path.exists(cf):
    for f in ('/tmp/w/survey-ccds-decam-dr11.fits.gz', '/tmp/w/survey-ccds-decam-dr10.fits.gz'):
        z = gzip.open(f, 'rb')
        def head():
            b = b''
            while True:
                b += z.read(2880)
                if any(b[k:k+80].startswith(b'END' + b' ' * 10) for k in range(len(b) - 2880, len(b), 80)): return fits.Header.fromstring(b.decode('latin1'))
        head(); H = head(); n = H['NAXIS2']; m = {'L': 'i1', 'B': 'u1', 'I': '>i2', 'J': '>i4', 'K': '>i8', 'E': '>f4', 'D': '>f8'}; dt = []
        for i in range(1, H['TFIELDS'] + 1): t = H[f'TFORM{i}'].strip(); k, c = int(t[:-1] or 1), t[-1]; dt.append((H[f'TTYPE{i}'].lower(), f'S{k}' if c == 'A' else m[c] if k == 1 else (m[c], (k,))))
        dt = np.dtype(dt); done = 0
        while done < n:
            k = min(400000, n - done); d = np.frombuffer(z.read(k * dt.itemsize), dt); done += k
            for r in d[np.isin(d['expnum'], list(exp))]: CH.setdefault(str(int(r['expnum'])), {})[r['ccdname'].decode().strip()] = [float(r[c]) for c in ('crval1', 'crval2', 'crpix1', 'crpix2', 'cd1_1', 'cd1_2', 'cd2_1', 'cd2_2', 'width', 'height')]
    json.dump(CH, open(cf, 'w'))
CH = json.load(open(cf)); out = {}
for i in ids:
    c = CH.get(i.split('-')[1], {}); L = []; jd = Time(V[i]['mid']).jd
    for n in NM.get(i, [])[:14]:
        time.sleep(.4)
        try: h = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(dict(format='text', COMMAND=f"'{n};'" if n.isdigit() else f"'DES={n};'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'W84'", TLIST=f"'{jd:.8f}'", QUANTITIES="'1,9'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES')), timeout=40).read().decode(); q = h[h.index('$$SOE') + 5:h.index('$$EOE')].strip().split(','); a, d, mv = float(q[3]), float(q[4]), q[5].strip()
        except Exception as e: print(i, n, repr(e)[:60]); continue
        for k, w in c.items():
            W = WCS(naxis=2); W.wcs.crval, W.wcs.crpix, W.wcs.cd, W.wcs.ctype = w[:2], w[2:4], [w[4:6], w[6:8]], ['RA---TAN', 'DEC--TAN']; x, y = W.all_world2pix([[a, d]], 1)[0]
            if 60 < x < w[8] - 60 and 60 < y < w[9] - 60: L.append((k, n, a, d, mv))
    out[i] = L; print(i, len(c), 'chips', L, flush=True)
json.dump(out, open('/tmp/w/q/ast_chips.json', 'w'))
