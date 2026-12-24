"""Our S13 1-3 object (995, 1995), DECam 2019 to 2024, carried to JD 2460000.5: barycentric ecliptic elements against Han et al. 2026, Table 1 (TESS TNO-9).
Own integrator (RK4, 1 day, Sun and Jupiter to Neptune from JPL Horizons). Control: TNO-1 style check with a known object, 2022 OU15 or Pluto."""
import math, re, sys, time, urllib.parse, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
GM = {'10': 2.9591220828559115e-4, '5': 2.825345909524226e-7, '6': 8.459715185680659e-8, '7': 1.292024916781969e-8, '8': 1.524358900784276e-8}; INNER = 2.9591220828559115e-4 * (1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708)
A, B = 2458668.5, 2460900.5
def vec(body, a, b, step, frame='FRAME'):
    q = dict(format='text', COMMAND=f"'{body}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS', CENTER="'500@0'", START_TIME=f"'JD{a}'", STOP_TIME=f"'JD{b}'", STEP_SIZE=f"'{step}'", REF_SYSTEM='ICRF', REF_PLANE=frame, OUT_UNITS='AU-D', VEC_TABLE='2', CSV_FORMAT='YES')
    t = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=45).read().decode(); s = t[t.index('$$SOE') + 5:t.index('$$EOE')]
    return np.array([[float(x) for x in [l.split(',')[0]] + l.split(',')[2:8]] for l in s.strip().splitlines()])
with ThreadPoolExecutor(3) as ex: P = dict(zip(GM, ex.map(lambda b: vec(b, A - 40, B + 40, '8 d'), GM)))
def at(b, t):                                                            # cubic Hermite between the 8-day points
    T = P[b]; k = min(max(int((t - T[0, 0]) / 8), 0), len(T) - 2); s = (t - T[k, 0]) / 8; p0, v0, p1, v1 = T[k, 1:4], T[k, 4:7] * 8, T[k + 1, 1:4], T[k + 1, 4:7] * 8
    return (2 * s**3 - 3 * s * s + 1) * p0 + (s**3 - 2 * s * s + s) * v0 + (3 * s * s - 2 * s**3) * p1 + (s**3 - s * s) * v1
def acc(x, t):
    a = 0
    for b in GM: d = at(b, t) - x; a = a + (GM[b] + (INNER if b == '10' else 0)) * d / np.linalg.norm(d)**3
    return a
def go(s, a, b, h=2.):
    n = int(round((b - a) / h)); t = a; x, v = np.array(s[:3], float), np.array(s[3:], float)
    for _ in range(n):
        k1, l1 = v, acc(x, t); k2, l2 = v + h / 2 * l1, acc(x + h / 2 * k1, t + h / 2); k3, l3 = v + h / 2 * l2, acc(x + h / 2 * k2, t + h / 2); k4, l4 = v + h * l3, acc(x + h * k3, t + h)
        x, v, t = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), v + h / 6 * (l1 + 2 * l2 + 2 * l3 + l4), t + h
    return np.r_[x, v]
eps = math.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, math.cos(eps), math.sin(eps)], [0, -math.sin(eps), math.cos(eps)]]); MU = sum(GM.values()) + INNER
def el(s):
    x, v = R @ s[:3], R @ s[3:]; r = np.linalg.norm(x); a = 1 / (2 / r - v @ v / MU); h = np.cross(x, v); e = np.cross(v, h) / MU - x / r; e = np.linalg.norm(e); return a, e, math.degrees(math.acos(h[2] / np.linalg.norm(h))), a * (1 - e)
S = [8.857043936, -22.030513372, -19.094317787, 0.00336503916, 0.00071801693, 0.00023479059]
s = go(S, A, 2460000.5); a, e, i, q = el(s); print(f'ours at JD 2460000.5, barycentric: a {a:.3f}  e {e:.4f}  i {i:.4f}  q {q:.3f}'); print('MIT TESS TNO-9 (Table 1):           a 39.22(7)  e 0.2394(27)  i 16.702(3)  q 29.83(5)')
for jd, lab, r9 in ((2460138.5, 'July 2023 (S67)', 31.0), (2460868.5, 'July 2025 (S94)', 31.3)):
    y = go(S, A, jd); d = y[:3] - at('10', jd); f = y[:3]; print(f'{lab}: distance from the Sun {np.linalg.norm(d):.3f} au, MIT {r9}; seen from the Sun-Earth centre RA {math.degrees(math.atan2(f[1], f[0])) % 360:.2f} Dec {math.degrees(math.asin(f[2] / np.linalg.norm(f))):.2f}')
c0, c1 = vec("DES=20134340;" if 0 else '9', A, A + 1, '1 d')[0, 1:], vec('9', 2460000.5, 2460001.5, '1 d')[0, 1:]; print('control, Pluto system carried over the same time: off by %.6f au' % np.linalg.norm(go(c0, A, 2460000.5)[:3] - c1[:3]))
print('seconds', round(time.time() - T0))
