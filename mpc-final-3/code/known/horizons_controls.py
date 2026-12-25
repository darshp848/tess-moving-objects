"""Listed objects near every added position: JPL sb_ident (all kinds; then TNO+CEN in a wide box) and IMCCE SkyBoT, with positive controls from JPL Horizons.
services.py ORBITS.json POSITIONS.json OUT.json     One request at a time to each host; saved after every answer."""
import sys, json, time, re, requests, numpy as np, core, ours
O = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); OUT = sys.argv[3]; UA = {'User-Agent': 'research-client'}; res = {'log': [], 'nights': {}}
TMO = 600; ONLY = sys.argv[4]                 # jpl or sky: two processes, one request at a time each
save = lambda: json.dump(res, open(OUT, 'w'), indent=1)
def get(u, p, tag):
    for k in range(4):
        try:
            r = requests.get(u, params=p, headers=UA, timeout=TMO)
            if r.status_code in (403, 503, 429): res['log'].append(f'{tag}: refused {r.status_code}'); time.sleep(30 * (k + 1)); continue
            if r.status_code != 200: res['log'].append(f'{tag}: http {r.status_code} {r.text[:200]}'); return None
            time.sleep(1); return r
        except Exception as x: res['log'].append(f'{tag}: {type(x).__name__}'); time.sleep(10 * (k + 1))
    return None
def sx(ra, de):
    h = ra / 15; H = int(h); m = (h - H) * 60; M = int(m); s = (m - M) * 60; a = abs(de); D = int(a); n = (a - D) * 60; N = int(n); q = (n - N) * 60
    return '%02d-%02d-%05.2f' % (H, M, s), ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (D, N, q)
def sep(r1, d1, r2, d2): return float(np.linalg.norm(core.unit(r1, d1) - core.unit(r2, d2)) * core.AS)
ang = lambda s, f: f * (-1 if s.strip()[0] == '-' else 1) * sum(abs(float(x)) / 60**i for i, x in enumerate(re.split(r"[:' \"]+", s.strip().strip('"'))[:3]))
def jpl(utc, stn, ra, de, hw, tag, **x):
    if ONLY != 'jpl': return None
    x0 = time.time()
    a, d = sx(ra, de); p = {'mpc-code': stn, 'obs-time': utc[:19].replace('T', '_'), 'mag-required': 'false', 'two-pass': 'true', 'suppress-first-pass': 'true', 'fov-ra-center': a, 'fov-dec-center': d, 'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw, **x}
    r = get('https://ssd-api.jpl.nasa.gov/sb_ident.api', p, tag)
    if r is None: return None
    j = r.json(); F = j.get('fields_second', []); L = []
    if 'error' in j or 'message' in j: res['log'].append(f'{tag}: {j.get("error") or j.get("message")}'); return None
    if not j.get('data_second_pass') and 'no matching' not in j.get('warning', '') and 'data_first_pass' not in j: res['log'].append(f'{tag}: unexpected keys {list(j)} {j.get("warning")}')
    for q in j.get('data_second_pass', []):
        z = dict(zip(F, q)); g = lambda s: next(v for k, v in z.items() if k.startswith(s)); r2, d2 = ang(g('Astrometric RA'), 15), ang(g('Astrometric Dec'), 1); L.append(dict(name=g('Object name'), ra=r2, dec=d2, sep=round(sep(ra, de, r2, d2), 1), rate_ra=float(g('RA rate')), rate_dec=float(g('Dec. rate')), mag=str(g('Visual magnitude')), row=z))
    return dict(seconds=round(time.time() - x0), observer=j.get('observer', {}), n=len(L), objects=sorted(L, key=lambda q: q['sep']), warning=j.get('warning'), n_first=j.get('n_first_pass'))
def skybot(utc, stn, ra, de, rad, tag):
    if ONLY != 'sky': return None
    jd = ours.iso(utc if utc.endswith('Z') else utc + 'Z')
    for code in (stn, {'W84': '807', 'T14': '568'}[stn], '500'):
        r = get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', {'-ep': f'{jd:.6f}', '-ra': f'{ra:.6f}', '-dec': f'{de:.6f}', '-rs': rad, '-mime': 'text', '-output': 'all', '-observer': code, '-loc': code, '-filter': 0, '-objFilter': 111, '-refsys': 'EQJ2000', '-from': 'client'}, tag)
        if r is None: return None
        t = r.text
        if re.search(r'(?i)flag:\s*-1|error', t) and 'No solar system object' not in t: res['log'].append(f'{tag}: observer {code}: {t[:160]}'); continue
        L = []
        for l in t.splitlines():
            q = [x.strip() for x in l.split('|')]
            if l.startswith('#') or len(q) < 12: continue
            r2, d2 = ang(q[2].replace(' ', ':'), 15), ang(q[3].replace(' ', ':'), 1); L.append(dict(name=f'{q[0]} {q[1]}', cls=q[4], mag=q[5], error=q[6], sep=round(sep(ra, de, r2, d2), 1), rate_ra=float(q[8]), rate_dec=float(q[9]), dist_sun=q[11]))
        return dict(observer=code, n=len(L), objects=sorted(L, key=lambda q: q['sep']), head=[l for l in t.splitlines() if l.startswith('#')][:4])
    return None
def horizons(cmd, utc, stn):
    r = get('https://ssd.jpl.nasa.gov/api/horizons.api', {'format': 'text', 'COMMAND': f"'{cmd}'", 'OBJ_DATA': 'NO', 'MAKE_EPHEM': 'YES', 'EPHEM_TYPE': 'OBSERVER', 'CENTER': f"'{stn}@399'", 'TLIST': f"'{core.utc2tdb(ours.iso(utc)) - 69.184 / 86400 + 0:.6f}'" if False else f"'{ours.iso(utc):.6f}'", 'QUANTITIES': "'1,3,9'", 'ANG_FORMAT': 'DEG', 'CSV_FORMAT': 'YES'}, 'horizons')
    m = re.search(r'\$\$SOE\n(.*?)\n\$\$EOE', r.text, re.S) if r else None
    if not m: res['log'].append('horizons no place: ' + (r.text[-200:] if r else '')); return None
    q = [x.strip() for x in m[1].split(',')]; return [float(x) for x in q[3:7]]
nights = {}
for k in ('A19', 'A32', 'A5', 'A24'):
    for p in A[k]['positions']: nights.setdefault((k, p['utc_mid'][:10]), p)
H = {}
for (k, d), p in nights.items(): H[f'{k} {d}'] = {nm: horizons(cmd, p['utc_mid'], p['stn']) for nm, cmd in (('136199 Eris', '136199;'), ('81298', '81298;'))}; print(k, d, H[f'{k} {d}'], flush=True)
json.dump(H, open(OUT, 'w')); print(res['log'])
