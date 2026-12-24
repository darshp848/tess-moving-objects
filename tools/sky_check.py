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
import math, time
T0 = time.time()
def elements():
    u = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode({'fields': 'full_name,epoch,e,a,i,om,w,ma,H,condition_code', 'sb-class': 'TNO,CEN', 'full-prec': 'true'}); d = json.loads(get(u))
    return [z for z in d['data'] if None not in z[1:8]]
def places(D, jd):
    ep, e, a, inc, om, w, ma = np.array([[float(q) for q in z[1:8]] for z in D]).T; k = .01720209895; inc, om, w, ma = np.radians([inc, om, w, ma]); ok = (e < 1) & (a > 0); a = np.where(ok, a, 1.); e = np.where(ok, e, 0.)
    M = np.remainder(ma + k * a ** -1.5 * (jd - ep) + np.pi, 2 * np.pi) - np.pi; E = M + e * np.sin(M)
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc)
    X = np.array([x * (co * cw - so * sw * ci) - y * (co * sw + so * cw * ci), x * (so * cw + co * sw * ci) - y * (so * sw - co * cw * ci), x * sw * si + y * cw * si])
    n = jd - 2451545.0; g = math.radians(357.529 + .98560028 * n); L = math.radians(280.459 + .98564736 * n + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); R = 1.00014 - .01671 * math.cos(g) - .00014 * math.cos(2 * g); L -= math.radians(n / 36525 * 1.396971)
    V = X + np.array([R * math.cos(L), R * math.sin(L), 0.])[:, None]; o = math.radians(23.4392911); V = np.array([V[0], V[1] * math.cos(o) - V[2] * math.sin(o), V[1] * math.sin(o) + V[2] * math.cos(o)]); d = np.linalg.norm(V, axis=0)
    r = np.linalg.norm(X, axis=0); return np.degrees(np.arctan2(V[1], V[0])) % 360, np.degrees(np.arcsin(V[2] / d)), r, d, ok
def narrow(q):
    a, b = sexa(q[2], q[3]); u = 'https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode({'sb-class': 'TNO,CEN', 'mpc-code': '500', 'obs-time': f'{F[q[1]] + 2457000:.5f}', 'fov-ra-center': a, 'fov-dec-center': b, 'fov-ra-hwidth': .5, 'fov-dec-hwidth': .5, 'two-pass': 'true', 'suppress-first-pass': 'true'})
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read())
    except urllib.error.HTTPError as e: return {'error': e.read().decode()[:200]}
    except Exception as e: return {'error': type(e).__name__}
with ThreadPoolExecutor(8) as ex: j = [ex.submit(narrow, q) for q in Q]; D = ex.submit(elements).result(); R = [z.result() for z in j]
print('distant objects in JPL list:', len(D), ' newest names:', [z[0].strip() for z in D if '(2026 ' in z[0]][-3:], ' of 2026:', sum('2026 ' in z[0] for z in D))
for q, r in zip(Q, R):
    jd = F[q[1]] + 2457000; ra, de, rs, d, ok = places(D, jd); s = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * math.sin(math.radians(q[3])) + np.cos(np.radians(de)) * math.cos(math.radians(q[3])) * np.cos(np.radians(ra - q[2])), -1, 1))); s[~ok] = 999; k = np.argsort(s)[:4]
    print(f'{chr(10)}{q[0]}  S{q[1][0]} {q[1][1]}-{q[1][2]}  RA {q[2]:.4f}  Dec {q[3]:+.4f}  JD {jd:.3f}')
    for i in k: print(f'   {D[i][0].strip():32s} {s[i]:7.3f} deg  r {rs[i]:.1f} au  V about {float(D[i][8] or 99) + 5 * math.log10(rs[i] * d[i]):.1f}  orbit quality {D[i][9]}')
    print('   JPL search, 0.5 deg:', r.get('error') or r.get('message') or [z[0] for z in (r.get('data_second_pass') or r.get('data') or [])], r.get('n_second_pass', ''))
print('seconds', round(time.time() - T0))
