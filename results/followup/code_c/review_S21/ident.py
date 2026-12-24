"""Step 4: identity. MPCORB / Distant / DAILY by elements and by two-body place, JPL sb_ident and SkyBoT at two nights, local reported-object lists by text."""
import gzip, json, re, os, time, numpy as np, requests, glob
W = '/home/user/work/fu_review2/'; S = requests.Session(); S.headers['User-Agent'] = 'python-requests'; out = {}
M = json.load(open(W + 'measured.json')); K = 0.01720209895
def unpack_epoch(p):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    from astropy.time import Time; return Time(f'{c}-{f(p[3]):02d}-{f(p[4]):02d}').jd
def place2body(a, e, i, node, peri, M0, ep, jd, obs):
    n = K / a ** 1.5; Mm = np.radians(M0) + n * (jd - ep); E = Mm
    for _ in range(50): E = Mm + e * np.sin(E)
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); i, node, peri = map(np.radians, (i, node, peri))
    cw, sw, cn, sn, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(i), np.sin(i)
    X = (cn * cw - sn * sw * ci) * x + (-cn * sw - sn * cw * ci) * y; Y = (sn * cw + cn * sw * ci) * x + (-sn * sw + cn * cw * ci) * y; Z = si * sw * x + si * cw * y
    eps = np.radians(23.4392911); v = np.array([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)]) - obs; r = np.linalg.norm(v)
    return np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2] / r))
import eph
nights = [('ksb_180221_090025', 2458170.875893), ('ksb_160211_070222', 2457429.793921)]
obs = {n: eph.earth(jd) - eph.bpos(10, jd) for n, jd in nights}
near = []; elem = []; ntot = 0; cache = {}
for fn in ('/home/user/work/kd/mpc/MPCORB.DAT.gz', '/home/user/work/kd/mpc/DAILY.DAT'):
    op = gzip.open if fn.endswith('.gz') else open; started = not fn.endswith('.gz')
    for l in op(fn, 'rt', errors='replace'):
        if not started:
            started = l.startswith('-----'); continue
        if len(l) < 104: continue
        try: a = float(l[92:103]); e = float(l[70:79]); inc = float(l[59:68])
        except ValueError: continue
        ntot += 1
        if a < 15: continue
        name = l[166:194].strip() or l[:7]
        if 38.4 < a < 40.4 and .22 < e < .32 and 21 < inc < 24: elem.append((name, a, e, inc))
        try:
            ep = cache.setdefault(l[20:25], unpack_epoch(l[20:25]))
            for n, jd in nights:
                ra, de = place2body(a, e, inc, float(l[48:57]), float(l[37:46]), float(l[26:35]), ep, jd, obs[n])
                d = np.hypot((ra - M[n]['ra']) * np.cos(np.radians(de)), de - M[n]['dec'])
                if d < 1.0: near.append((name, n, round(float(d), 3), a, e, inc))
        except Exception as x: pass
out['mpcorb'] = dict(orbits_read=ntot, element_box='a 38.4-40.4, e 0.22-0.32, i 21-24', in_element_box=elem, within_1deg_twobody=near)
lines = [l for l in open('/home/user/work/kd/mpc/Distant.txt', errors='replace')]; out['distant_txt_lines'] = len(lines)
def hms(x, sep='-'):
    s = '' if x >= 0 else 'M'; x = abs(x); h = int(x); m = int((x - h) * 60); return f'{s}{h:02d}{sep}{m:02d}{sep}{(x - h - m / 60) * 3600:05.2f}'
from astropy.time import Time
for n, jd in nights:
    m = M[n]; t = Time(m['mjd_mid_header'], format='mjd').strftime('%Y-%m-%d_%H:%M:%S')
    try:
        r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': 'a', 'mpc-code': '695', 'obs-time': t, 'fov-ra-center': hms(m['ra'] / 15), 'fov-dec-center': hms(m['dec']), 'fov-ra-hwidth': '0.25', 'fov-dec-hwidth': '0.25', 'two-pass': 'true', 'mag-required': 'false'}, timeout=(15, 150)).json()
        rows = r.get('data_second_pass') or r.get('data_first_pass') or []
        out['sb_ident_' + n] = dict(n=len(rows) if isinstance(rows, list) else rows, n_first=r.get('n_first_pass'), n_second=r.get('n_second_pass'), fields=r.get('fields_second'), rows=rows[:40], err=r.get('message') or r.get('error'))
    except Exception as x: out['sb_ident_' + n] = dict(fail=repr(x)[:200])
    try:
        r = S.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': f'{m["mjd_mid_header"] + 2400000.5:.6f}', '-ra': f'{m["ra"]:.5f}', '-dec': f'{m["dec"]:.5f}', '-rd': '0.25', '-mime': 'text', '-output': 'object', '-loc': '695', '-filter': '0', '-objFilter': '111', '-from': 'review', '-refsys': 'EQJ2000'}, timeout=(15, 150))
        out['skybot_' + n] = dict(status=r.status_code, text=r.text[:3000])
    except Exception as x: out['skybot_' + n] = dict(fail=repr(x)[:200])
json.dump(out, open(W + 'ident.json', 'w'), indent=1)
print(json.dumps(out['mpcorb'])[:3000]); 
for k in out:
    if k.startswith('sb_') or k.startswith('sky'): print(k, json.dumps(out[k])[:2500])
