"""Sky places of peaks 3 and 4 (and the Sector 50 partner) from public TESS headers, tested on known objects in the same
fields, then every catalogued small body near them from JPL's live service. Light: one 40 kB header piece for each field."""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); B = 'https://stpubdata.s3.amazonaws.com/'; UA = {'User-Agent': 'python-urllib'}


def get(u, rng=None):
    h = dict(UA); h.update({'Range': f'bytes={rng}'} if rng else {}); return urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=45).read()


def header(sec, cam, ccd, btjd):
    """WCS cards of a frame near the middle of the sector. File names hold year, day and time."""
    import datetime as dt
    d = dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=btjd + 2457000 - 2451545.0)
    for back in range(0, 4):
        q = d - dt.timedelta(days=back); p = f'tess/public/ffi/s{sec:04d}/{q.year}/{q.timetuple().tm_yday:03d}/{cam}-{ccd}/'
        k = [x for x in re.findall(r'<Key>([^<]+)</Key>', get(B + '?list-type=2&prefix=' + urllib.parse.quote(p)).decode()) if x.endswith('ffic.fits')]
        if k: break
    raw = get(B + k[len(k) // 2], '0-60000').decode('latin1'); C = {}
    for i in range(0, len(raw) - 80, 80):
        c = raw[i:i + 80]; m = re.match(r"^((?:CRVAL|CRPIX)\d|CD\d_\d|[AB]_\d_\d|[AB]_ORDER)\s*=\s*([-+0-9.EeD]+)", c)
        if m: C[m[1]] = float(m[2].replace('D', 'E'))
    return C, k[len(k) // 2].split('/')[-1]


def sky(C, x, y):
    """Search pixels (0-based, 44 columns trimmed) to RA, Dec with TAN-SIP."""
    u, v = x + 44 + 1 - C['CRPIX1'], y + 1 - C['CRPIX2']; f = {}
    for a in 'AB': f[a] = sum(w * u ** int(k[2]) * v ** int(k[4]) for k, w in C.items() if re.match(a + r'_\d_\d', k))
    u, v = u + f['A'], v + f['B']; X, Y = np.radians([C['CD1_1'] * u + C['CD1_2'] * v, C['CD2_1'] * u + C['CD2_2'] * v]); a0, d0 = np.radians([C['CRVAL1'], C['CRVAL2']])
    D = np.cos(d0) - Y * np.sin(d0); return np.degrees(a0 + np.arctan2(X, D)) % 360, np.degrees(np.arctan2(np.sin(d0) + Y * np.cos(d0), np.hypot(X, D)))


def sexa(ra, de):
    h = ra / 15; s = 'M' if de < 0 else ''; de = abs(de); f = lambda z: (int(z), int(z * 60 % 60), z * 3600 % 60)
    return '%02d-%02d-%05.2f' % f(h), s + '%02d-%02d-%04.1f' % f(de)


def jpl(ra, de, jd, w, vlim):
    a, b = sexa(ra, de); u = 'https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode({'mpc-code': '500', 'obs-time': f'{jd:.5f}', 'fov-ra-center': a, 'fov-dec-center': b, 'fov-ra-hwidth': w, 'fov-dec-hwidth': w, 'vmag-lim': vlim, 'two-pass': 'true', 'suppress-first-pass': 'true'})
    try: return json.loads(get(u))
    except urllib.error.HTTPError as e: return {'error': e.read().decode()[:300]}


F = {(23, 1, 2): 1941.4937, (50, 1, 2): 2678.4144, (19, 1, 4): 1828.6386}
P = [('Makemake (test)', (23, 1, 2), 1008.6, 229.2), ('signal 3', (23, 1, 2), 729.4, 253.2), ('Makemake (test)', (50, 1, 2), 1782.3, 200.9), ('partner of 3', (50, 1, 2), 1306.5, 211.9),
     ('2003 VS2 (test)', (19, 1, 4), 685.3, 710.9), ('2010 WD81 (test)', (19, 1, 4), 385.9, 1734.0), ('signal 4', (19, 1, 4), 71.9, 1900.3)]
with ThreadPoolExecutor(3) as ex: H = dict(zip(F, ex.map(lambda k: header(*k, F[k]), F)))
Q = [(n, k, *sky(H[k][0], x, y)) for n, k, x, y in P]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(lambda q: jpl(q[2], q[3], F[q[1]] + 2457000, 0.25, 26), Q))
for q, r in zip(Q, R):
    print(f'\n{q[0]}  S{q[1][0]} {q[1][1]}-{q[1][2]}  RA {q[2]:.4f}  Dec {q[3]:+.4f}  JD {F[q[1]] + 2457000:.3f}  frame {H[q[1]][1][:18]}')
    if 'error' in r or 'message' in r: print('  JPL:', r.get('error') or r.get('message')); continue
    fl = r.get('fields_second') or r.get('fields') or []; da = r.get('data_second_pass') or r.get('data') or []
    if q is Q[0]: print('  columns:', fl)
    rows = [dict(zip(fl, z)) for z in da]; key = [c for c in fl if 'dist' in c.lower() and 'norm' in c.lower()]; rr = [c for c in fl if 'rate' in c.lower()]
    slow = [z for z in rows if len(rr) >= 2 and np.hypot(*[float(z[c]) for c in rr[:2]]) < 12]; near = sorted(rows, key=lambda z: float(z[key[0]]) if key else 0)[:3]
    print(f'  {len(rows)} catalogued bodies within 0.25 deg down to V 26; slow ones (under 12 arcsec/h): {len(slow)}')
    for z in slow: print('   slow:', list(z.values()))
    for z in near: print('   nearest:', list(z.values()))
