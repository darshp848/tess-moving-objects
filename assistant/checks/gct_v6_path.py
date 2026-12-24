"""Carry signal 3's orbit to the date of every published OrbitSift v6 position and list how close the nearest ones come.
Plain Sun orbit about the solar system's centre (good to well under 60 arcsec over 20 years here), tested on signal 3's own 11 images."""
import io, json, re, subprocess, sys, tarfile, csv
from datetime import datetime, timezone
import numpy as np
import urllib.parse, urllib.request
from scipy.interpolate import CubicSpline
sys.stdout.reconfigure(encoding='utf-8')
q_ = dict(format='text', COMMAND="'399'", OBJ_DATA="'NO'", EPHEM_TYPE="'VECTORS'", CENTER="'@0'", START_TIME="'2002-12-01'", STOP_TIME="'2027-02-01'",
          STEP_SIZE="'4 d'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_TABLE="'1'", CSV_FORMAT="'YES'")
txt_ = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q_), timeout=40).read().decode()
E_ = np.array([[float(w) for w in (l.split(',')[0], *l.split(',')[2:5])] for l in txt_[txt_.index('$$SOE') + 5:txt_.index('$$EOE')].strip().splitlines()])
EARTH = CubicSpline(E_[:, 0], E_[:, 1:])
MU = 2.9591220828559115e-4 * 1.0013418; C = 173.1446327
S = json.load(open('p3_state.json')); X0 = np.array(S['state'], float); EP = float(S['epoch'])


def kepler(st, dt):
    """Positions after dt days (array), universal variables, bound orbit."""
    r0, v0 = st[:3], st[3:]; R = np.linalg.norm(r0); al = 2 / R - v0 @ v0 / MU; sq = np.sqrt(MU); x = sq * al * dt; s = r0 @ v0 / sq
    for _ in range(60):
        z = al * x * x; c = (1 - np.cos(np.sqrt(z + 1e-30))) / (z + 1e-30); q = np.sqrt(z + 1e-30); k = np.where(z > 1e-8, (q - np.sin(q)) / q**3, 1 / 6)
        c = np.where(z > 1e-8, c, .5); F = s * x * x * c + (1 - al * R) * x**3 * k + R * x - sq * dt; D = s * x * (1 - z * k) + (1 - al * R) * x * x * c + R; d = F / D; x = x - d
        if np.abs(d).max() < 1e-11: break
    z = al * x * x; q = np.sqrt(z + 1e-30); c = np.where(z > 1e-8, (1 - np.cos(q)) / (z + 1e-30), .5); k = np.where(z > 1e-8, (q - np.sin(q)) / q**3, 1 / 6)
    f = 1 - x * x / R * c; g = dt - x**3 / sq * k; return f[:, None] * r0 + g[:, None] * v0


def place(jd_utc):
    t = np.asarray(jd_utc) + 69.18 / 86400; E = EARTH(t); lt = 0.
    for _ in range(3): V = kepler(X0, t - lt - EP) - E; rho = np.linalg.norm(V, axis=1); lt = rho / C
    return np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360, np.degrees(np.arcsin(V[:, 2] / rho))


jd = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).replace(tzinfo=timezone.utc).timestamp() / 86400 + 2440587.5
own = [l.split('|') for l in open('signal3_mpc_draft.psv', encoding='utf-8') if l.startswith('|TMO')]
T, A, D = (np.array(q) for q in zip(*[(jd(r[5]), float(r[6]), float(r[7])) for r in own])); a, d = place(T)
sep = np.hypot((a - A) * np.cos(np.radians(D)), d - D) * 3600; print('test on our own 11 images, arcsec off:', np.round(sep, 1))
rows = []
for m in (z := tarfile.open('gct_v6/src.tgz')).getmembers():
    if not m.name.endswith('.psv'): continue
    h = None
    for l in z.extractfile(m).read().decode('utf-8', 'replace').splitlines():
        v = [q.strip() for q in l.split('|')]
        if 'obsTime' in v: h = v
        elif h and l[:1] not in '#!' and len(v) >= len(h) - 1:
            g = dict(zip(h, v))
            try: rows.append((g.get('trkSub') or g.get('provID'), g['obsTime'], jd(g['obsTime']), float(g['ra']), float(g['dec'])))
            except (KeyError, ValueError): pass
t, ra, de = (np.array([r[k] for r in rows]) for k in (2, 3, 4)); a, d = place(t); s = np.hypot(((ra - a + 180) % 360 - 180) * np.cos(np.radians(de)), de - d)
o = np.argsort(s)[:4]; print(len(rows), 'published positions; nearest to signal 3 at the same moment, deg:', [(rows[i][0], rows[i][1][:10], round(float(s[i]), 3)) for i in o])
cat = subprocess.run(['git', '-C', 'tess-moving-objects', 'grep', '-lE', 'GCT0[56][0-9][0-9]', 'origin/known-desk'], capture_output=True, text=True).stdout.split(); print('files on known-desk with the newest GCT numbers:', cat[:5])
for f in cat[:3]:
    q = subprocess.run(['git', '-C', 'tess-moving-objects', 'show', f], capture_output=True).stdout.decode('utf-8', 'replace'); print('  ', f[-50:], 'highest', max(re.findall(r'GCT0\d\d\d', q)), 'different', len(set(re.findall(r'GCT0\d\d\d', q))))
