"""Listed objects near every added position: JPL sb_ident (all kinds; then TNO+CEN in a wide box) and IMCCE SkyBoT, with positive controls from JPL Horizons.
services.py ORBITS.json POSITIONS.json OUT.json     One request at a time to each host; saved after every answer."""
import sys, json, time, re, requests, numpy as np, core, ours
O = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); OUT = sys.argv[3]; UA = {'User-Agent': 'research-client'}; res = {'log': [], 'nights': {}}
TMO = 240; ONLY = sys.argv[4]                 # jpl or sky: two processes, one request at a time each
save = lambda: json.dump(res, open(OUT, 'w'), indent=1)
def get(u, p, tag):
    for k in range(6):
        try:
            r = requests.get(u, params=p, headers=UA, timeout=TMO)
            if r.status_code in (403, 503, 429): res['log'].append(f'{tag}: refused {r.status_code}'); time.sleep(30 * (k + 1)); continue
            if r.status_code != 200: res['log'].append(f'{tag}: http {r.status_code} {r.text[:200]}'); return None
            time.sleep(1); return r
        except Exception as x:
            res['log'].append(f'{tag}: {type(x).__name__}')
            if 'Timeout' in type(x).__name__: return None
            time.sleep(10 * (k + 1))
    return None
def sx(ra, de):
    h = ra / 15; H = int(h); m = (h - H) * 60; M = int(m); s = (m - M) * 60; a = abs(de); D = int(a); n = (a - D) * 60; N = int(n); q = (n - N) * 60
    return '%02d-%02d-%05.2f' % (H, M, s), ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (D, N, q)
def sep(r1, d1, r2, d2): return float(np.linalg.norm(core.unit(r1, d1) - core.unit(r2, d2)) * core.AS)
ang = lambda s, f: f * (-1 if s.strip()[0] == '-' else 1) * sum(abs(float(x)) / 60**i for i, x in enumerate(re.split(r"[:' \"]+", s.strip().strip('"'))[:3]))
def jpl(utc, stn, ra, de, hw, tag, two=True, **x):
    if ONLY != 'jpl': return None
    x0 = time.time()
    a, d = sx(ra, de); p = {'mpc-code': stn, 'obs-time': utc[:19].replace('T', '_'), 'mag-required': 'false', **(dict([('two-pass', 'true'), ('suppress-first-pass', 'true')]) if two else {'two-pass': 'false'}), 'fov-ra-center': a, 'fov-dec-center': d, 'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw, **x}
    r = get('https://ssd-api.jpl.nasa.gov/sb_ident.api', p, tag)
    if r is None: return None
    j = r.json(); F = j.get('fields_second' if two else 'fields_first', []); L = []
    if 'error' in j or 'message' in j: res['log'].append(f'{tag}: {j.get("error") or j.get("message")}'); return None
    if not j.get('data_second_pass') and 'no matching' not in j.get('warning', '') and 'data_first_pass' not in j: res['log'].append(f'{tag}: unexpected keys {list(j)} {j.get("warning")}')
    for q in j.get('data_second_pass' if two else 'data_first_pass', []):
        z = dict(zip(F, q)); g = lambda s: next(v for k, v in z.items() if k.startswith(s)); r2, d2 = ang(g('Astrometric RA'), 15), ang(g('Astrometric Dec'), 1); L.append(dict(name=g('Object name'), ra=r2, dec=d2, sep=round(sep(ra, de, r2, d2), 1), rate_ra=float(g('RA rate')), rate_dec=float(z.get('Dec. rate (\"/h)', z.get('Dec rate (\"/h)'))), mag=str(g('Visual magnitude')), row=z))
    return dict(seconds=round(time.time() - x0), observer=j.get('observer', {}), n=len(L), objects=sorted(L, key=lambda q: q['sep'])[:40], warning=j.get('warning'), n_first=j.get('n_first_pass'))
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
FIRST = ['A19 2013-04-03', 'A19 2014-03-05', 'A19 2015-03-10', 'A19 2019-06-06', 'A19 2021-01-26', 'A24 2024-08-24', 'A32 2005-04-15']          # nights of the accepted positions first
for (k, d), p in sorted(nights.items(), key=lambda x: ' '.join(x[0]) not in FIRST):
    o = O[k]; u, s, ra, de = p['utc_mid'], p['stn'], p['ra_deg'], p['dec_deg']; j = ours.iso(u); jj = np.array([j - 1 / 24, j, j + 1 / 24]); ob = core.ground(jj, s); D = core.look(np.array(o['state']), o['epoch'], core.utc2tdb(jj), ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; F = core.frame(D[1]); v = (D[2] - D[0]) @ F.T * core.AS / 2
    R = dict(utc=u, stn=s, ra=ra, dec=de, our_mag=p.get('mag'), our_band=p.get('band'), our_rate_east_north=[round(float(x), 3) for x in v[:2]], our_place_miss=round(float(np.linalg.norm(D[1] - core.unit(ra, de)) * core.AS), 3)); res['nights'][f'{k} {d}'] = R
    R['jpl_all'] = jpl(u, s, ra, de, 0.055, f'{k} {d} jpl asteroids two-pass', **{'sb-kind': 'a'}); save()
    R['jpl_tno_cen'] = jpl(u, s, ra, de, 2, f'{k} {d} jpl TNO,CEN', **{'sb-class': 'TNO,CEN'}); save()
    R['jpl_comets'] = jpl(u, s, ra, de, 3, f'{k} {d} jpl comets', **{'sb-kind': 'c'}); save()
    R['skybot'] = skybot(u, s, ra, de, 900, f'{k} {d} skybot'); save()
    R['controls'] = {}
    for nm, cmd in (('136199 Eris', '136199;'), ('81298', '81298;')):
        if ONLY == 'jpl': h = horizons(cmd, u, s)
        else: h = json.load(open(sys.argv[5]))[f'{k} {d}'][nm]
        c = dict(horizons=h)
        if h:
            a = jpl(u, s, h[0], h[1], 0.02, f'{k} {d} control {nm} jpl', **{'sb-kind': 'a'}); b = skybot(u, s, h[0], h[1], 180, f'{k} {d} control {nm} skybot'); key = nm.split()[0]
            for t, x in ((('jpl', a),) if ONLY == 'jpl' else (('skybot', b),)): c[t] = next((dict(name=q['name'], sep=q['sep'], rate=[q['rate_ra'], q['rate_dec']]) for q in x['objects'] if key in q['name'].split()), 'NOT RETURNED') if x else 'NO ANSWER'
        R['controls'][nm] = c; save()
    f = lambda x: 'none' if x is None else f"{x['n']} nearest " + '; '.join(f"{q['name']} {q['sep']}\" {q['rate_ra']}/{q['rate_dec']} m{q['mag']}" for q in x['objects'][:2])
    print(time.strftime('%H:%M:%S'), k, d, R['our_rate_east_north'], '\n  jpl', f(R['jpl_all']), '\n  tno', f(R['jpl_tno_cen']), '\n  com', f(R['jpl_comets']), '\n  sky', f(R['skybot']), '\n  ctl', json.dumps(R['controls']), flush=True)
print(res['log'])
