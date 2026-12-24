"""Every MPC orbit (MPCORB + daily update) against each night's place: two-body preselection within 2.5 deg (motion of the planets makes it wrong by up to about a degree), then n-body with orbit.py, then nearest objects within 10 arcmin.
known_all.py  -> /tmp/w/known/all.json. Test: known asteroids of the same images against JPL Horizons."""
import sys, os, gzip, csv, json, datetime as dt, numpy as np; sys.path.insert(0, sys.path[0]); import known as k; from orbit import *
from concurrent.futures import ProcessPoolExecutor
C = k.W + 'allorb.npz'; B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
def load():
    if not os.path.exists(C):
        Q, N = [], []; cache = {}
        for f, op in ((k.W + 'MPCORB.DAT.gz', gzip.open), (k.W + 'DAILY.DAT', open)):
            for l in op(f, 'rt', encoding='latin1'):
                if len(l) < 160 or l[0] == '-': continue
                try: q = [float(l[92:103]), float(l[70:79]), float(l[59:68]), float(l[48:57]), float(l[37:46]), float(l[26:35])]
                except ValueError: continue
                if q[1] >= 1: continue
                s = l[20:25]
                if s not in cache: cache[s] = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5
                try: h = float(l[8:13])
                except ValueError: h = 99.
                Q.append([cache[s]] + q + [h]); N.append(l[166:194].strip() or l[:7])
        np.savez(C, q=np.array(Q), n=np.array(N))
    Z = np.load(C); return Z['q'], Z['n']
def state(q):
    """Two-body heliocentric ICRF state at own epoch."""
    e, a = q[:, 2], q[:, 1]; d = 1e-3; R = [(None, *r[:7]) for r in q]; t0 = q[:, 0]; f = lambda s: kepq(q, t0 + s); return f(0.), (f(d) - f(-d)) / (2 * d)
def kepq(q, t):
    jd, a, e = q[:, 0], q[:, 1], q[:, 2]; i, N, w, M = np.radians(q[:, 3:7]).T; M = M + np.sqrt(GMS / a**3) * (t - jd); M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + e * np.sin(M)
    for _ in range(25): E -= np.clip((E - e * np.sin(E) - M) / (1 - e * np.cos(E)), -.5, .5)
    X, Y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); c, s = np.cos, np.sin
    x = X * (c(N) * c(w) - s(N) * s(w) * c(i)) - Y * (c(N) * s(w) + s(N) * c(w) * c(i)); y = X * (s(N) * c(w) + c(N) * s(w) * c(i)) + Y * (c(N) * c(w) * c(i) - s(N) * s(w)); z = X * s(w) * s(i) + Y * c(w) * s(i); o = np.radians(23.43929111); return np.c_[x, y * c(o) - z * s(o), y * s(o) + z * c(o)]
def night(a):
    key, utc, stn, ra, de = a; q, n = load(); jd, O = observer([utc.replace(' ', 'T') + ':30'], [stn]); sun = K[0, 10].compute(jd[0]) / AU; v = kepq(q, jd[0] - .012) + sun - O[0]; D = np.linalg.norm(v, axis=1); u = k.unit(np.array([ra]), np.array([de]))[0]; s = np.degrees(np.linalg.norm(v / D[:, None] - u, axis=1)); V = q[:, 7] + 5 * np.log10(D * np.linalg.norm(v - sun + O[0], axis=1)); m = np.flatnonzero((s < 2.5) & ((V < 25.5) | (q[:, 7] > 90)))
    out = []
    for ep in np.unique(q[m, 0]):
        j = m[q[m, 0] == ep]; X, W = state(q[j]); p, w = K[0, 10].compute_and_differentiate(ep); f = solve_ivp(rhs, (ep, jd[0] - .3), np.c_[X + p / AU, W + w / AU].ravel(), method='DOP853', rtol=1e-8, atol=1e-10, dense_output=True).sol
        lt = D[j] / CL
        for _ in range(2): Y = f(jd[0] - .1).reshape(-1, 6); Y = Y[:, :3] + Y[:, 3:] * (.1 - lt)[:, None] - O[0]; lt = np.linalg.norm(Y, axis=1) / CL
        z = Y / np.linalg.norm(Y, axis=1)[:, None]; r1 = np.degrees(np.arctan2(z[:, 1], z[:, 0])) % 360; d1 = np.degrees(np.arcsin(z[:, 2])); sp = np.hypot(*diff(r1, d1, ra, de).T); out += [(round(float(a_), 1), str(n[b]), round(float(V[b]), 1), round(float(c_), 6), round(float(d_), 6)) for a_, b, c_, d_ in zip(sp, j, r1, d1) if a_ < 1200]
    out.sort(); return dict(key=key, utc=utc, stn=stn, checked=len(m), within_2arcmin=[o for o in out if o[0] < 120], nearest=out[:3], n_20arcmin=len(out))
if __name__ == '__main__':
    load(); J, have = [], set()
    for o in ('A13', 'A14', 'A2'):
        for r in csv.DictReader(open(f'mpc/inputs/{o}_exposures.csv')):
            key = f"{o} {r['approx_utc'][:10]}"
            if key not in have: have.add(key); J.append((key, r['approx_utc'], r['stn'], float(r['ra_approx']), float(r['dec_approx'])))
    R = []
    with ProcessPoolExecutor(2) as p:
        for r in p.map(night, J): R.append(r); print(r['key'], 'orbits moved', r['checked'], '| within 2 arcmin', r['within_2arcmin'], '| nearest', r['nearest'][:1], '| within 20 arcmin', r['n_20arcmin'], flush=True)
    json.dump(R, open(k.W + 'all.json', 'w'))
    import requests                                                                                        # test
    for key in ('A2 2018-10-13', 'A14 2009-12-13', 'A13 2016-02-13'):
        r = next(x for x in R if x['key'] == key); a = r['nearest'][0]; des = a[1].split(')')[-1].strip() if '(' not in a[1] else a[1].split('(')[1].split(')')[0]; h = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='json', COMMAND=f"'{des};'", CENTER=f"'{r['stn']}@399'", EPHEM_TYPE="'OBSERVER'", QUANTITIES="'1'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", TLIST="'%.8f'" % Time(r['utc'].replace(' ', 'T') + ':30').jd, OBJ_DATA="'NO'"), timeout=40).json()['result']
        try: l = h.split('$$SOE')[1].split(','); print('TEST', key, a[1], 'own minus Horizons', diff([a[3]], [a[4]], float(l[3]), float(l[4]))[0].round(2), 'arcsec')
        except Exception as e: print('TEST', key, a[1], 'failed', h[-200:])
