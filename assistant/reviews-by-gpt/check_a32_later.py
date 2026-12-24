"""Does the orbit of A32 that branch survey-e published at 18:47 UTC (images of 2018 to 2021 only) lead to the places GPT-6.3 Astra found later in images of 2022 to 2025?
State from s0037_1216_995.md. Sun, four giant planets and the inner planets' mass added to the Sun; places of Sun, planets and observatory W84 from JPL Horizons."""
import re, sys, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); C = 173.1446326847; K = 0.01720209895 ** 2
E0 = 2459319.819836; Y = np.array([-17.887898, -2.689101, -10.052466, 0.00209254, -0.00425699, -0.00075872])
# UTC, RA, Dec from Astra's table (rows it kept)
M = ['2018-05-05T02:56:18.788 172.371339 -24.515902', '2019-01-29T05:06:03.335 179.841722 -27.201123', '2021-03-01T08:03:22.099 189.341675 -30.447517', '2022-05-10T23:43:44.608 192.523985 -30.854179',
     '2024-02-12T06:33:03.865 207.331978 -33.480390', '2024-02-17T06:48:15.206 207.295389 -33.540815', '2025-04-17T09:04:19.878 212.000586 -34.024537', '2025-04-18T08:41:20.070 211.960737 -34.012139']
M = [(m.split()[0], (np.datetime64(m.split()[0]) - np.datetime64('2000-01-01T12:00:00')) / np.timedelta64(1, 'us') / 86400e6 + 2451545.0 + 69.184 / 86400, float(m.split()[1]), float(m.split()[2])) for m in M]


def vec(n, center, times):
    t = "'" + ' '.join(f'{x:.7f}' for x in times) + "'" if not isinstance(times, dict) else None
    q = dict(format='text', COMMAND=f"'{n}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER=f"'{center}'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_TABLE="'1'", CSV_FORMAT="'YES'")
    q.update(dict(TLIST=t) if t else times); r = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=50).read().decode()
    m = re.search(r'\$\$SOE\s*(.*?)\s*\$\$EOE', r, re.S); assert m, r[-500:]
    return np.array([[float(x) for x in l.split(',')[2:5]] for l in m[1].strip().split('\n')])


A, B, H = 2458220.5, 2460800.5, 10; G = np.arange(A, B + 1, H); grid = dict(START_TIME=f"'JD{A}'", STOP_TIME=f"'JD{B}'", STEP_SIZE=f"'{H}d'")
from concurrent.futures import ThreadPoolExecutor
GMS = {'10': 1 + 1 / 6023600 + 1 / 408523.7 + 1 / 328900.56 + 1 / 3098708, '5': 1 / 1047.3486, '6': 1 / 3497.898, '7': 1 / 22902.98, '8': 1 / 19412.24}
with ThreadPoolExecutor(3) as ex: P = dict(zip(GMS, ex.map(lambda n: vec(n, '@0', grid), GMS)))
obs = -vec('0', '807@399', [m[1] for m in M])                    # the barycenter seen from Cerro Tololo, turned round


def body(n, t):
    i = min(max(int((t - A) / H) - 1, 0), len(G) - 4); x = (t - G[i:i + 4]) / H; w = [np.prod([(t - G[i + k]) / (G[i + j] - G[i + k]) for k in range(4) if k != j]) for j in range(4)]; return np.array(w) @ P[n][i:i + 4]


def rhs(t, y):
    a = np.zeros(3)
    for n, m in GMS.items(): d = body(n, t) - y[:3]; a += K * m * d / np.linalg.norm(d) ** 3
    return np.r_[y[3:], a]


def go(t):
    n = max(1, int(abs(t - E0) / 10)); h = (t - E0) / n; y, s = Y.copy(), E0
    for _ in range(n): a = rhs(s, y); b = rhs(s + h / 2, y + h / 2 * a); c = rhs(s + h / 2, y + h / 2 * b); d = rhs(s + h, y + h * c); y = y + h / 6 * (a + 2 * b + 2 * c + d); s += h
    return y


for (u, t, ra, de), o in zip(M, obs):
    y = go(t); q = y[:3] - o
    for _ in range(3): lt = np.linalg.norm(q) / C; q = y[:3] - y[3:] * lt - o
    r, d = np.degrees(np.arctan2(q[1], q[0])) % 360, np.degrees(np.arcsin(q[2] / np.linalg.norm(q)))
    print(f'{u[:16]}  measured minus predicted: {(ra - r) * np.cos(np.radians(de)) * 3600:+.2f} E {(de - d) * 3600:+.2f} N arcsec', '(used for that orbit)' if u < '2022' else '(found later)')
