"""Exact predicted places of signal 3 from the lead's barycentric state (Kepler orbit about the barycentre with the Sun-plus-planets mass,
observer at Cerro Tololo from JPL Horizons, one light-time solution). Tested on the 11 measured places, then the unused images."""
import json, math, re, sys, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); S = r'.'
from datetime import datetime
J = json.load(open(S + r'\peak3_v2.json')); O = J['orbit']; s = np.array(O['barycentric_icrf_state_au_auday']); t0 = O['epoch_jd_tdb']; mu = .01720209895**2 * 1.0013418; c = 173.144632674
def kepler(X, V, dt):                                                       # universal variable
    r0 = np.linalg.norm(X); v2 = V @ V; al = 2 / r0 - v2 / mu; q = X @ V / math.sqrt(mu); x = math.sqrt(mu) * dt * al
    for _ in range(80):
        z = al * x * x; C = (1 - math.cos(math.sqrt(z))) / z if z > 1e-12 else .5 - z / 24; K = (math.sqrt(z) - math.sin(math.sqrt(z))) / z**1.5 if z > 1e-12 else 1 / 6 - z / 120
        f = q * x * x * C + (1 - al * r0) * x**3 * K + r0 * x - math.sqrt(mu) * dt; d = q * x * (1 - z * K) + (1 - al * r0) * x * x * C + r0; x -= f / d
        if abs(f / d) < 1e-13: break
    f = 1 - x * x / r0 * C; g = dt - x**3 / math.sqrt(mu) * K; return f * X + g * V
u = lambda q: datetime.fromisoformat(q.replace('Z', '') + '+00:00').timestamp() / 86400 + 2440587.5
T = [(o['utc_mid'], o['ra_deg'], o['dec_deg']) for o in J['observations'] if o['obscode'] == 'W84'] + [('2025-06-01T03:22:38.09', None, (204.2114, 20.20327)), ('2017-03-28T05:12:34.0', None, (194.66235, 24.80764))]
jd = [u(a) + 69.184 / 86400 for a, *_ in T]
q = {'format': 'json', 'COMMAND': "'0'", 'CENTER': "'W84@399'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'1'", 'CSV_FORMAT': "'YES'", 'TLIST': "'" + ','.join(f'{j:.7f}' for j in jd) + "'", 'TIME_TYPE': "'TDB'", 'OBJ_DATA': "'NO'"}
r = json.loads(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=30).read())['result']
if '$$SOE' not in r: print(r[-900:]); sys.exit(1)
L = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; P = {round(float(l[0]), 5): -np.array([float(v) for v in l[2:5]]) for l in L}
for (a, ra, de), j in zip(T, jd):
    E = P[min(P, key=lambda k: abs(k - j))]; lt = .24
    for _ in range(4): X = kepler(s[:3], s[3:], j - lt - t0) - E; lt = np.linalg.norm(X) / c
    pr = math.degrees(math.atan2(X[1], X[0])) % 360; pd = math.degrees(math.asin(X[2] / np.linalg.norm(X))); k = math.cos(math.radians(pd)) * 3600
    if ra is not None: print(a, f'measured minus predicted {(ra - pr) * k:+.2f} {(de - pd) * 3600:+.2f} arcsec')
    else: dx, dy = (pr - de[0]) * k, (pd - de[1]) * 3600; print(a, f'PREDICTED {pr:.6f} {pd:+.6f}; from chip centre {dx:+.0f} {dy:+.0f} arcsec; to the chip edge {537.6 - abs(dx):.0f} (RA) {268.7 - abs(dy):.0f} (Dec) arcsec')
