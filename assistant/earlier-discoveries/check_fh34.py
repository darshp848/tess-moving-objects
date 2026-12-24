"""A32 against 2026 FH34: same plane within 0.6 degrees, so compare places and motion while 2026 FH34 was observed. A32: state from s0037_1216_995.md, two bodies about the Sun."""
import json, re, sys, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); C = 173.1446326847; GM = 0.01720209895 ** 2 * 1.00134
get = lambda u, q: urllib.request.urlopen(u + '?' + urllib.parse.urlencode(q), timeout=40).read().decode()


def vec(n, ts):
    q = dict(format='text', COMMAND=f"'{n}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'@0'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_TABLE="'2'", CSV_FORMAT="'YES'", TLIST="'" + ' '.join(f'{t:.6f}' for t in ts) + "'")
    r = get('https://ssd.jpl.nasa.gov/api/horizons.api', q); m = re.search(r'\$\$SOE\s*(.*?)\s*\$\$EOE', r, re.S)
    assert m, r[-600:]
    return np.array([[float(x) for x in l.split(',')[2:8]] for l in m[1].strip().split('\n')])


def kepler(x, v, dt):
    """two-body step with universal variables"""
    r0 = np.linalg.norm(x); vr = x @ v / r0; al = 2 / r0 - v @ v / GM; s = np.sqrt(GM) * abs(al) * dt
    def cs(z):
        if z > 1e-8: q = np.sqrt(z); return (1 - np.cos(q)) / z, (q - np.sin(q)) / q ** 3
        return .5 - z / 24, 1 / 6 - z / 120
    for _ in range(50):
        c, S = cs(al * s * s); f = r0 * vr / np.sqrt(GM) * s * s * c + (1 - al * r0) * s ** 3 * S + r0 * s - np.sqrt(GM) * dt
        d = r0 * vr / np.sqrt(GM) * s * (1 - al * s * s * S) + (1 - al * r0) * s * s * c + r0; s -= f / d
        if abs(f / d) < 1e-12: break
    c, S = cs(al * s * s); return (1 - s * s / r0 * c) * x + (dt - s ** 3 / np.sqrt(GM) * S) * v


o = json.loads(get('https://ssd-api.jpl.nasa.gov/sbdb.api', dict(sstr='2026 FH34', **{'full-prec': '0', 'phys-par': '1'})))['orbit']
print('2026 FH34: arc', o['data_arc'], 'days,', o['n_obs_used'], 'observations,', o['first_obs'], 'to', o['last_obs'], ', condition code', o['condition_code'], '; sigma', {e['name']: e['sigma'] for e in o['elements'] if e['name'] in ('a', 'e', 'q', 'i', 'om')})
E0 = 2459319.819836; X = np.array([-17.887898, -2.689101, -10.052466]); V = np.array([0.00209254, -0.00425699, -0.00075872])
S0 = vec('10', [E0])[0]; ts = [2459274.836]
for d in (o['first_obs'], o['last_obs']): ts.append((np.datetime64(d) - np.datetime64('2000-01-01')).astype(int) + 2451544.5)
T = sorted(ts + [t + 1 for t in ts]); e, s, f = vec('399', T), vec('10', T), vec('DES=2026 FH34;', T)


def look(q): return np.degrees(np.arctan2(q[1], q[0])) % 360, np.degrees(np.arcsin(q[2] / np.linalg.norm(q)))


R = []
for k, t in enumerate(T):
    dt = 0
    for _ in range(4): h = kepler(X - S0[:3], V - S0[3:], t - dt - E0); q = h + s[k, :3] - e[k, :3]; dt = np.linalg.norm(q) / C
    g = f[k, :3] - e[k, :3]; g = g - f[k, 3:] * np.linalg.norm(g) / C; R.append((t, *look(q), np.linalg.norm(h), *look(g), np.linalg.norm(f[k, :3] - s[k, :3])))
for a, b in zip(R[::2], R[1::2]):
    m = lambda i: (round((b[i] - a[i]) * np.cos(np.radians(a[i + 1])) * 3600), round((b[i + 1] - a[i + 1]) * 3600)); u = lambda r, d: np.array([np.cos(np.radians(d)) * np.cos(np.radians(r)), np.cos(np.radians(d)) * np.sin(np.radians(r)), np.sin(np.radians(d))])
    print(f'JD {a[0]:.1f}: A32 {a[1]:.3f} {a[2]:.3f}, {a[3]:.1f} au, {m(1)} arcsec/day | 2026 FH34 {a[4]:.3f} {a[5]:.3f}, {a[6]:.1f} au, {m(4)} | apart {np.degrees(np.arccos(np.clip(u(a[1], a[2]) @ u(a[4], a[5]), -1, 1))):.1f} deg')
print('check: A32 measured 1 March 2021 (JD 2459274.8): 189.342 -30.448')
