"""Coverage only: does the public Rubin alert stream hold anything within 1 deg of the 2026 paths of A4, A5, A6, A8, A9, A10?
Controls (24 Dec 2026, 16:34 UTC): 1-degree circles return 4330 objects at XMM-LSS (35.6, -4.8) and 49 at (135, -3), so an empty answer is a real one; the richest deep fields time out at 1 degree.
Usage: rubin_cover.py out.json [days between circles] [names]. Two-body places, good to a few hundredths of a degree. No alert is compared with a predicted place here."""
import json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from math import *
K = 0.01720209895; EPS = radians(23.4392911)
def kep_rv(a, e, i, node, peri, M):
    i, node, peri, M = map(radians, (i, node, peri, M)); E = M if e < .8 else pi * (1 if M > 0 else -1) * .5
    for _ in range(300): E -= max(-.5, min(.5, (E - e * sin(E) - M) / (1 - e * cos(E))))
    r = a * (1 - e * cos(E)); x, y = a * (cos(E) - e), a * sqrt(1 - e * e) * sin(E); n = K / a ** 1.5
    vx, vy = -a * a * n / r * sin(E), a * a * n / r * sqrt(1 - e * e) * cos(E)
    def rot(x, y):
        X = (cos(node) * cos(peri) - sin(node) * sin(peri) * cos(i)) * x + (-cos(node) * sin(peri) - sin(node) * cos(peri) * cos(i)) * y
        Y = (sin(node) * cos(peri) + cos(node) * sin(peri) * cos(i)) * x + (-sin(node) * sin(peri) + cos(node) * cos(peri) * cos(i)) * y
        Z = sin(peri) * sin(i) * x + cos(peri) * sin(i) * y
        return [X, Y * cos(EPS) - Z * sin(EPS), Y * sin(EPS) + Z * cos(EPS)]
    return rot(x, y) + rot(vx, vy)
def step(s, days):  # leapfrog, 1-day steps are ample for 5 au and more
    s = list(s); n = int(abs(days)) + 1; h = days / n
    acc = lambda q: [-K * K * c / (q[0] ** 2 + q[1] ** 2 + q[2] ** 2) ** 1.5 for c in q]
    a = acc(s[:3])
    for _ in range(n):
        v = [s[3 + k] + a[k] * h / 2 for k in range(3)]; p = [s[k] + v[k] * h for k in range(3)]; a = acc(p)
        s = p + [v[k] + a[k] * h / 2 for k in range(3)]
    return s
def earth(jd):
    d = jd - 2451545.0; g = radians(357.529 + .98560028 * d)
    l = radians(280.459 + .98564736 * d - d / 36525 * 1.397) + radians(1.915) * sin(g) + radians(.02) * sin(2 * g); R = 1.00014 - .01671 * cos(g)
    return [-R * cos(l), -R * sin(l) * cos(EPS), -R * sin(l) * sin(EPS)]
def radec(s, jd):
    o = earth(jd); x = [s[k] - o[k] for k in range(3)]
    return degrees(atan2(x[1], x[0])) % 360, degrees(atan2(x[2], hypot(x[0], x[1])))
# A5: the mean anomaly is chosen so that the place of 27 January 2019 (RA 120.667, Dec +2.813) comes out
best = min(range(0, 3600), key=lambda m: abs(radec(kep_rv(47.61, .0657, 30.857, 267.0, 263.7, m / 10 - 180), 2458510.7)[0] - 120.667) + 100 * (abs(radec(kep_rv(47.61, .0657, 30.857, 267.0, 263.7, m / 10 - 180), 2458510.7)[1] - 2.813) > 3))
O = {'A4': (2458503.6686, kep_rv(41.6009, .127649, 18.47264, 237.46676, 181.43268, 51.91)), 'A5': (2458510.7, kep_rv(47.61, .0657, 30.857, 267.0, 263.7, best / 10 - 180)),
     'A6': (2458479.087, [0.6215121, 13.5953753, 2.9687773, -0.0050548958, -0.0009110905, 0.0012691986]), 'A8': (2458367.7764, [6.9423820, -0.9638104, -2.0378748, 0.0013957288, 0.0059456274, 0.0031846021]),
     'A9': (2458610.2382, [-12.9427028, -8.0953833, -8.5829722, -0.0037481513, 0.0043399242, -0.0009369375]), 'A10': (2458777.1934, kep_rv(42.854, .882, 7.472, 288.676, 117.928, 359.591))}
U = 'https://api.lsst.fink-portal.org/api/v1/conesearch?'
def ask(q):
    n, jd, r, d = q
    for k in range(3):
        try:
            z = json.loads(urllib.request.urlopen(U + urllib.parse.urlencode(dict(ra=round(r, 4), dec=round(d, 4), radius=3600, n=100)), timeout=25).read()); return n, jd, r, d, len(z)
        except Exception as x: err = type(x).__name__; time.sleep(2)
    return n, jd, r, d, err
DT = float(sys.argv[2]) if len(sys.argv) > 2 else 30.4; NAMES = sys.argv[3:]
Q = [('control', 0, 35.6, -4.8), ('control', 0, 135., -3.)]
for n, (t, s) in O.items():
    if NAMES and n not in NAMES: continue
    jd = 2461041.5 + 5
    while jd < 2461041.5 + 357: r, d = radec(step(s, jd - t), jd); Q.append((n, jd, r, d)); jd += DT
with ThreadPoolExecutor(4) as p: A = list(p.map(ask, Q))
for n in ['control', *O]:
    B = [a for a in A if a[0] == n]
    if not B: continue
    gap = max([hypot((b[2] - a[2]) * cos(radians(a[3])), b[3] - a[3]) for a, b in zip(B, B[1:])] or [0])
    print(n, len(B), 'circles, largest step', round(gap, 2), 'deg; failed', sum(isinstance(b[4], str) for b in B), '; with alerts', [f'{b[2]:.2f}{b[3]:+.2f}:{b[4]}' for b in B if not isinstance(b[4], str) and b[4]])
json.dump(A, open(sys.argv[1], 'w'))
