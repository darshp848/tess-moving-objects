"""Is anything fixed at the place of a passing ZTF night? Difference images of the 6 deepest nights 3 to 120 days away that hold the place, one stack per night, plus the deep Pan-STARRS stack catalogue. python ztffixed.py s17|p4 NIGHTS_RESULT.json OUT.json LIST.json ..."""
import sys, json, collections, io, numpy as np, ls1, ztf1night as Z, night
from matplotlib.path import Path; from concurrent.futures import ThreadPoolExecutor
nm, f, out = sys.argv[1:4]; I = {}
for g in sys.argv[4:]:
    for v in json.load(open(g)).values():
        for x in v: I[x[0]] = x
R = [r for r in json.load(open(f)) if r.get('sn', 0) >= 5]; T = json.load(open(f)); place = {}; O = []; jobs = []; C = json.load(open(ls1.SP + f'/nights_{nm}.json')); C = {t[0]: t for t in C}
M = dict(zip(('zr', 'zg', 'zi'), (22.35, 22.95, 22.15) if nm == 'p4' else (21.95, 22.85, 21.6)))
import places; orb = json.load(open('../../results/archive/' + ('peak4_orbit2.json' if nm == 'p4' else 's17_orbit7.json')))
for r in R:
    p = places.places(orb, [(r['jd_mid'], 'I41')], n=100)[0]; dec = p['dec'] + r['dN'] / 3600; ra = p['ra'] + r['dE'] / 3600 / np.cos(np.radians(dec)); r.update(ra=ra, dec=dec, cov=p['cov']); N = collections.defaultdict(list)
    for x in I.values():
        jd = x[1] + 15.5 / 86400
        if not 3 <= abs(jd - r['jd_mid']) <= 120 or x[5] >= 2 ** 25 or x[4] < 19.5: continue
        q = np.array(x[6]).reshape(4, 2); P = np.c_[(q[:, 0] - ra) * np.cos(np.radians(dec)), q[:, 1] - dec] * 3600; e = np.roll(P, -1, 0) - P
        if not Path(P).contains_point((0, 0)) or np.min(abs(P[:, 0] * e[:, 1] - P[:, 1] * e[:, 0]) / np.hypot(*e.T)) < 90: continue
        fl = x[0].split('_')[3]; N[int(np.floor(jd - .1))].append(dict(name=x[0], filt=fl, maglim=x[4], ra=ra, dec=dec, sn=5 * 10 ** (.4 * (x[4] - M[fl]))))
    best = sorted(N.items(), key=lambda t: -sum(y['sn'] ** 2 for y in t[1]))[:6]; r['jobs'] = best; jobs += [y for _, v in best for y in v]
def one(x):
    try: return x['name'], x['ra'], Z.load(x)
    except Exception as e: return x['name'], x['ra'], None
with ThreadPoolExecutor(4) as ex: G = {(a, b): c for a, b, c in ex.map(one, jobs)}
n = np.arange(-Z.H, Z.H + Z.G / 2, Z.G); E, N_ = np.meshgrid(n, n); near = np.hypot(E, N_) <= 1.0; far = np.hypot(E, N_) > 8
for r in R:
    A = B = 0; L = []
    for k, v in r['jobs']:
        a = b = 0; m = 0
        for x in v:
            z = G.get((x['name'], x['ra']))
            if z is None: continue
            s1 = z[0] / np.sqrt(np.maximum(z[1], 1e-12)); q = 1.4826 * np.median(abs(s1[z[1] > 0])); a = a + z[0] / q ** 2; b = b + z[1] / q ** 2; m += 1
        if not m: continue
        S = a / np.sqrt(np.maximum(b, 1e-12)); c = np.median(S[far]); s = 1.4826 * np.median(abs(S[far] - c)); L.append(dict(night=k, n=m, listed=round(float(np.sqrt(sum(y['sn'] ** 2 for y in v))), 2), at_place=round(float((S[2 * Z.H, 2 * Z.H] - c) / s), 2), max1=round(float(((S - c) / s)[near].max()), 2))); A = A + a; B = B + b
    S = A / np.sqrt(np.maximum(B, 1e-12)); c = np.median(S[far]); s = 1.4826 * np.median(abs(S[far] - c)); al = float((S[2 * Z.H, 2 * Z.H] - c) / s)
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', dict(ra=f"{r['ra']:.6f}", dec=f"{r['dec']:.6f}", radius=.006, columns='[raStack,decStack,gPSFMag,rPSFMag,iPSFMag,zPSFMag]')).text; Q = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1, ndmin=2); w = None
    if Q.size: h = np.hypot((Q[:, 0] - r['ra']) * np.cos(np.radians(r['dec'])), Q[:, 1] - r['dec']) * 3600; j = h.argmin(); w = [round(float(h[j]), 2), [round(float(v), 2) if np.isfinite(v) and v > 0 else None for v in Q[j, 2:]]]
    O.append(dict(night=r['night'], utc=r['utc'], ra=r['ra'], dec=r['dec'], cov=r['cov'], sn=r['sn'], width=r['width'], other_nights=L, other_all=round(al, 2), ps1_nearest=w, passes=bool(max([x['max1'] for x in L] + [0]) < 3.5 and al < 3.5 and (w is None or w[0] > 1.5) and abs(r['width'] - 1) < .4 and len(L) >= 2))); print(r['night'], r['utc'][:16], 'SN %.1f w %.2f' % (r['sn'], r['width']), f"{r['ra']:.6f} {r['dec']:+.6f}", 'others', [(x['at_place'], x['max1']) for x in L], 'all %.1f' % al, 'PS1', w, 'PASS' if O[-1]['passes'] else 'FAIL', flush=True)
json.dump(O, open(out, 'w'), indent=0)
