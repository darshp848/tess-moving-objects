"""Which asteroids stood in the CFHT field on 15 April 2005: orbits of the JPL small-body database (inclination over 12 deg, since the field is 20 deg off the ecliptic; H under 18.3), integrated back with Jupiter and Saturn. Only a pre-selection; the exact places come from Horizons."""
import sys, os, json, urllib.request, urllib.parse, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import splits as S; from astropy.time import Time
f = '/tmp/w/a32/sbdb18.json'
if not os.path.exists(f):
    c = json.dumps({"AND": ["H|LT|18.3", "i|GT|12", "a|LT|5.6", "a|GT|1.8"]}); u = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?'+urllib.parse.urlencode({'fields': 'pdes,epoch,e,a,i,om,w,ma,H', 'sb-kind': 'a', 'sb-ns': 'n', 'sb-cdata': c}); b = urllib.request.urlopen(u, timeout=300).read(); open(f, 'wb').write(b)
D = json.load(open(f))['data']; n = [d[0] for d in D]; A = np.array([[float(x or 'nan') for x in d[1:]] for d in D]); print(len(n), 'bodies', flush=True); ok = np.isfinite(A).all(1); n = np.array(n)[ok]; A = A[ok]
ep = np.median(A[:, 0]); G = 0.01720209895**2; e, a = A[:, 1], A[:, 2]; inc, om, w, ma = np.radians(A[:, 3:7]).T; ma = ma+np.sqrt(G/a**3)*(ep-A[:, 0]); E = ma+e*np.sin(ma)
for _ in range(20): E = E-(E-e*np.sin(E)-ma)/(1-e*np.cos(E))
x, y = a*(np.cos(E)-e), a*np.sqrt(1-e*e)*np.sin(E); nn = np.sqrt(G/a**3)/(1-e*np.cos(E)); vx, vy = -a*np.sin(E)*nn, a*np.sqrt(1-e*e)*np.cos(E)*nn
cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc); P = np.array([cw*co-sw*so*ci, cw*so+sw*co*ci, sw*si]).T; Q = np.array([-sw*co-cw*so*ci, -sw*so+cw*co*ci, cw*si]).T
r = P*x[:, None]+Q*y[:, None]; v = P*vx[:, None]+Q*vy[:, None]; ob = np.radians(84381.448/3600); R = np.array([[1, 0, 0], [0, np.cos(ob), -np.sin(ob)], [0, np.sin(ob), np.cos(ob)]]); r, v = r@R.T, v@R.T
t1 = Time('2005-04-15T06:01:35').tdb.jd; K = S.K; AU = S.AU; hel = lambda b, t: (K[0, b].compute(t)-K[0, 10].compute(t))/AU; M = {5: 1/1047.3486, 6: 1/3497.9}
def acc(r, t):
    q = -G*r/np.sum(r*r, 1)[:, None]**1.5
    for b, m in M.items(): p = hel(b, t); d = p-r; q = q+G*m*(d/np.sum(d*d, 1)[:, None]**1.5-p/np.sum(p*p)**1.5)
    return q
def run(r, v, step):
    N = int(np.ceil((ep-t1)/step)); h = (t1-ep)/N; t = ep; g = acc(r, t)
    for k in range(N): v = v+g*h/2; r = r+v*h; t += h; g = acc(r, t); v = v+g*h/2
    ea = np.asarray(S.earth(np.array([t1]))[0]); ea = ea-K[0, 10].compute(t1)/AU; d = r-ea; dl = np.linalg.norm(d, axis=1); d = (r-v*(dl*.0057755)[:, None])-ea; dl = np.linalg.norm(d, axis=1); rr = np.linalg.norm(r, axis=1)
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2]/dl)), A[:, 7]+5*np.log10(dl*rr)+.9
# first a coarse run (8 day steps, wrong by up to some degrees), then the bodies within 8 deg with steps of 1 day
ra, de, V = run(r, v, 8.); s = (abs(ra-134.46) < 8) & (abs(de+3.34) < 8) & (V < 22); print(s.sum(), 'within 8 deg', flush=True); n, A, r, v = n[s], A[s], r[s], v[s]; ra, de, V = run(r, v, 1.)
s = (abs(ra-134.46) < .56) & (abs(de+3.34) < .56) & (V < 21.6); print(s.sum(), 'near the field'); C = [(str(n[i]), round(float(ra[i]), 3), round(float(de[i]), 3), round(float(V[i]), 1)) for i in np.where(s)[0]]; [print(c) for c in C]; json.dump(C, open('/tmp/w/a32/back.json', 'w'))
