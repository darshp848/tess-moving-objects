"""Known asteroids on the chips of the S17 object's DECam images: measured minus JPL Horizons. Rule: RULES.txt."""
import json, sys, time, re, requests, numpy as np, ls1, nochip, meas; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor
P = [p for p in json.load(open('../../results/archive/s17_positions.json')) if p['image'].startswith('c4d')]
def bot(p):
    for k in range(5):
        try:
            r = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': p['jd_mid'], '-ra': p['ra'], '-dec': p['dec'], '-rd': .33, '-mime': 'json', '-observer': 'W84', '-output': 'basic', '-filter': 0}, timeout=90)
            if r.status_code == 200 and r.text.strip().startswith('['): return r.json()
        except (requests.RequestException, ValueError): pass
        time.sleep(4 + 3 * k)
    return []
def hor(num, jd):
    for k in range(4):
        try:
            t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=f"'{num};'", OBJ_DATA='NO', EPHEM_TYPE='OBSERVER', CENTER="'W84@399'", TLIST=f"'{jd:.8f}'", QUANTITIES="'1,3,9,36'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES'), timeout=60).text; v = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); return [float(x) if x.strip() not in ('n.a.', '') else np.nan for x in v[3:10]]
        except (requests.RequestException, IndexError, ValueError): time.sleep(2 + 2 * k)
    return None
def one(p):
    B = bot(p); o = []
    if p['key'].startswith('c4d'): k = nochip.load(p['key']); layer = 'ls-dr10'
    else: k = p['key']; layer = 'ls-dr10'
    a, h = ls1.ccd(k, layer); w = WCS(h); print(p['image'], 'SkyBoT', len(B), 'chip', a.shape, flush=True)
    for v in B:
        n = str(v.get('Num', '')).strip(); m = float(v.get('VMag (mag)') or 99)
        if not n.isdigit() or not 17 <= m <= 21.5: continue
        r = float(v.get('_RAJ2000') or v['RA (hms)']) if '_RAJ2000' in v else None
        ra = v['RA (hms)'].split(); de = v['DEC (dms)'].split(); r = 15 * (float(ra[0]) + float(ra[1]) / 60 + float(ra[2]) / 3600); d = (abs(float(de[0])) + float(de[1]) / 60 + float(de[2]) / 3600) * (-1 if de[0].startswith('-') else 1); x, y = w.all_world2pix(r, d, 0)
        if not (60 < x < a.shape[1] - 60 and 60 < y < a.shape[0] - 60): continue
        H = hor(n, p['jd_mid'])
        if H is None: o.append(dict(image=p['image'], num=n, name=v['Name'], note='no Horizons answer')); continue
        try: q = meas.decam(k, H[0], H[1], p['jd_mid'], p['filt'], inj=40, verbose=0); c = np.cos(np.radians(H[1])); o.append(dict(image=p['image'], num=n, name=v['Name'], V=H[4], rate=[H[2], H[3]], snr=q['snr'], mag=q['mag'], dE=(q['ra'] - H[0]) * c * 3600, dN=(q['dec'] - H[1]) * 3600, sig=q['sig'], jpl3sig=H[5:7], used=bool(q['snr'] >= 8 and np.hypot((q['ra'] - H[0]) * c, q['dec'] - H[1]) * 3600 < 1.5)))
        except Exception as e: o.append(dict(image=p['image'], num=n, name=v['Name'], V=H[4], note=type(e).__name__ + ' ' + str(e)[:60]))
        print({a_: (np.round(b, 3).tolist() if isinstance(b, (float, list)) else b) for a_, b in o[-1].items()}, flush=True)
    return o
R = sum([one(p) for p in P], []); json.dump(R, open('../../results/archive/s17_asteroid_control.json', 'w'), indent=0, default=float); U = [r for r in R if r.get('used')]; print(len(R), 'on the chips,', len(U), 'used')
if U: print('median dE %.3f dN %.3f' % (np.median([r['dE'] for r in U]), np.median([r['dN'] for r in U]))); [print(i, 'mean %.3f %.3f' % (np.mean([r['dE'] for r in U if r['image'] == i]), np.mean([r['dN'] for r in U if r['image'] == i])), sum(r['image'] == i for r in U)) for i in sorted({r['image'] for r in U})]
