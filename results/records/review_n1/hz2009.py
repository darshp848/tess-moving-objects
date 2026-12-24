"""Reviewer, step 4d. JPL sb_ident timed out twice (290 s each) for 14 December 2009. Replacement:
every MPCORB orbit whose two-body place on 2009-12-14 is within 1.5 deg of the CFHT source and whose two-body V is
brighter than 25 gets a JPL Horizons place for 2009-12-14 05:28 UTC from Mauna Kea (568). Listed: the nearest, and all
within 120 arcsec. hz2009.py MPCORB.gz DE440s.bsp OUT.json"""
import sys, gzip, numpy as np, json, re, time, requests
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
import own_orbit as oo
K = oo.K; AU = oo.AU; kg = 0.01720209895; RA0, DE0 = 28.95754, 16.73777; JD = 2455179.72778
rows = []; names = []; ec = {}
def ue(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[s[0]] + int(s[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55; return Time('%04d-%02d-%02d' % (c, f(s[3]), f(s[4])), scale='tt').jd
for l in gzip.open(sys.argv[1], 'rt', encoding='latin1'):
    if len(l) < 160 or not l[26:35].strip(): continue
    try:
        k = l[20:25]; ep = ec[k] if k in ec else ec.setdefault(k, ue(k)); rows.append((ep, float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), float(l[70:79]), float(l[92:103]), float(l[8:13]) if l[8:13].strip() else 99.)); names.append(l[166:194].strip())
    except (ValueError, KeyError): pass
A = np.array(rows); ep, M0, peri, node, inc, ecc, a, H = A.T; ok = ecc < 0.999
n = kg / np.where(ok, a, 1) ** 1.5; M = np.radians(M0) + n * (JD - ep); E = M.copy()
for _ in range(80): E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
xp = a * (np.cos(E) - ecc); yp = a * np.sqrt(np.clip(1 - ecc ** 2, 0, None)) * np.sin(E); w, O, i = np.radians(peri), np.radians(node), np.radians(inc)
x = (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i)) * xp + (-np.sin(w) * np.cos(O) - np.cos(w) * np.sin(O) * np.cos(i)) * yp
y = (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i)) * xp + (-np.sin(w) * np.sin(O) + np.cos(w) * np.cos(O) * np.cos(i)) * yp
z = np.sin(w) * np.sin(i) * xp + np.cos(w) * np.sin(i) * yp; e_ = np.radians(23.4392911); y, z = y * np.cos(e_) - z * np.sin(e_), y * np.sin(e_) + z * np.cos(e_)
g = (K[0, 3].compute(JD) + K[3, 399].compute(JD)) / AU; hel = np.array([x, y, z]); X = hel + (K[0, 10].compute(JD) / AU - g)[:, None]; dist = np.linalg.norm(X, axis=0); r = np.linalg.norm(hel, axis=0)
ra = np.degrees(np.arctan2(X[1], X[0])) % 360; de = np.degrees(np.arcsin(X[2] / dist)); sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(DE0)) + np.cos(np.radians(de)) * np.cos(np.radians(DE0)) * np.cos(np.radians(ra - RA0)), -1, 1)))
V = H + 5 * np.log10(np.maximum(r * dist, 1e-3)) + 0.5        # 0.5 mag for phase, rough
R0, R1, VL = [float(v) for v in (sys.argv[4:7] if len(sys.argv) > 6 else (0, 1.5, 25))]; sel = np.where(ok & (sep >= R0) & (sep < R1) & (V < VL))[0]; print('two-body: %.1f to %.1f deg' % (R0, R1), int((ok & (sep >= R0) & (sep < R1)).sum()), '; of these V < %.1f:' % VL, len(sel), flush=True)
def one(j):
    nm = names[j]; m = re.match(r'\((\d+)\)', nm); cmd = f"'{m[1]};'" if m else f"'DES={nm};'"
    q = dict(format='text', COMMAND=cmd, OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'568'", TLIST=f"'{JD}'", QUANTITIES="'1,3,9'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
    for k in range(3):
        try:
            t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=(10, 40), headers={'User-Agent': 'python-requests'}).text
            if '$$SOE' in t:
                c = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); f = lambda s: float(s) if s.strip() not in ('n.a.', '') else float('nan'); return j, f(c[3]), f(c[4]), f(c[5]), f(c[6]), f(c[7])
            if 'No matches' in t or 'Multiple' in t: return j, None
        except requests.RequestException: pass
        time.sleep(1 + k)
    return j, None
out = []; miss = []; t0 = time.time()
with ThreadPoolExecutor(3) as p:
    for k, r_ in enumerate(p.map(one, sel)):
        if r_[1] is None: miss.append(names[r_[0]]); continue
        j, a_, d_, ua, ud, v = r_; out.append(dict(name=names[j], dE=((a_ - RA0 + 180) % 360 - 180) * np.cos(np.radians(DE0)) * 3600, dN=(d_ - DE0) * 3600, rate_E=ua, rate_N=ud, V=v, twobody_sep_deg=float(sep[j])))
        if k % 100 == 99: print(k + 1, 'done, %.0f s' % (time.time() - t0), flush=True)
for o in out: o['dist'] = float(np.hypot(o['dE'], o['dN']))
out.sort(key=lambda o: o['dist']); json.dump(dict(objects=out, no_answer=miss), open(sys.argv[3], 'w'))
print('Horizons places:', len(out), '; no answer:', len(miss), miss[:8])
print('within 120 arcsec of the CFHT source:', [o for o in out if o['dist'] < 120])
print('nearest five:'); [print('   %-28s %.0f arcsec (%+.0f E %+.0f N), rate %+.1f %+.1f arcsec/h, V %.1f; two-body place was %.2f deg off' % (o['name'], o['dist'], o['dE'], o['dN'], o['rate_E'], o['rate_N'], o['V'], o['twobody_sep_deg'])) for o in out[:5]]
d = np.array([o['dist'] for o in out]); tb = np.array([o['twobody_sep_deg'] for o in out]) * 3600; print('two-body error for this set (Horizons distance minus two-body distance): median %.0f arcsec, 95%% %.0f arcsec, max %.0f arcsec' % (np.median(np.abs(d - tb)), np.percentile(np.abs(d - tb), 95), np.abs(d - tb).max()))
slow = [o for o in out if np.hypot(o['rate_E'], o['rate_N']) < 6 and o['dist'] < 1800]; print('slower than 6 arcsec/h within 30 arcmin:', [(o['name'], round(o['dist']), round(o['rate_E'], 1), round(o['rate_N'], 1), o['V']) for o in slow])
