"""Check against JPL Horizons: Bienor state from Horizons, then places from I41 and W84 over 25 years."""
import requests, re, numpy as np, eph
def hz(**k):
    k = {'format': 'text', **{a: f"'{b}'" for a, b in k.items()}}; return requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=k, timeout=60).text
t0 = 2458828.5
for name in ('54598;', '136199;'):
    r = hz(COMMAND=name, EPHEM_TYPE='VECTORS', CENTER='@0', TLIST=str(t0), OUT_UNITS='AU-D', REF_PLANE='FRAME', VEC_TABLE='2', CSV_FORMAT='YES', OBJ_DATA='NO'); q = r.split('$$SOE')[1].split('$$EOE')[0].split(','); S = [float(x) for x in q[2:8]]
    J = [2452000.75, 2455000.9, 2457000.8, 2459000.7, 2461000.85]; f = eph.integrate([S], t0, min(J), max(J))
    for s in ('I41', 'W84', '568'):
        r = hz(COMMAND=name, EPHEM_TYPE='OBSERVER', CENTER=s + '@399', TLIST=' '.join(map(str, J)), QUANTITIES='1,20', ANG_FORMAT='DEG', CSV_FORMAT='YES', OBJ_DATA='NO', EXTRA_PREC='YES'); L = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
        ra, de = eph.sky(f, J, s); print(name, s, [(round((ra[0, i] - float(l[3])) * 3600 * np.cos(np.radians(de[0, i])), 3), round((de[0, i] - float(l[4])) * 3600, 3)) for i, l in enumerate(L)])
