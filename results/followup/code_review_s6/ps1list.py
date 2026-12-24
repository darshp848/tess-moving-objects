import sys, json, time, numpy as np, requests; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *; from concurrent.futures import ThreadPoolExecutor
import warnings; warnings.filterwarnings('ignore')
F = json.load(open('/home/user/data/fu/review_s6/misc/family.json')); ep = F['epoch']; fam = [f for f in F['fam'] if 0.1 < f['lam'] < 0.8]
orbs = [Orbit(np.array(f['state']), ep, 2455190., ep + 1) for f in fam]; lam = [f['lam'] for f in fam]; print('family values', lam, flush=True)
T = np.load('/home/user/data/fu/review_s6/misc/table.npz'); mj = T['mjd']; RD = T['radec']; P = np.array([[np.interp(0.448, T['lam'], RD[:, i, k]) for k in (0, 1)] for i in range(len(mj))])
S = requests.Session(); S.headers['User-Agent'] = 'research-client/1.0'
def sunra(m): 
    jd = m + 2400000.5; e = earth(jd) - body(10, jd); return -e / np.linalg.norm(e)
days = []
for i, m in enumerate(mj):
    if m < 55240 or m > 56750 or i % 2: continue
    ra, de = np.radians(P[i]); u = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
    if np.degrees(np.arccos(u @ sunra(m))) > 50: days.append((m, P[i, 0], P[i, 1]))
print('query days', len(days), flush=True)
def q(d):
    for k in range(4):
        try:
            r = S.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', params=dict(ra=f'{d[1]:.5f}', dec=f'{d[2]:.5f}', type='warp', filters='griz'), timeout=(10, 60))
            if r.ok and r.text.startswith('projcell'): return [l.split() for l in r.text.strip().splitlines()[1:] if abs(float(l.split()[5]) - d[0]) <= 1.01]
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    print('no answer', d[0], flush=True); return []
with ThreadPoolExecutor(4) as p: R = sum(p.map(q, days), [])
out = {}
for r in R:
    m = float(r[5]); jd, ob = observer(m, 'ps1'); pp = [o.radec(jd, ob)[:2] for o in orbs]; out[r[7]] = dict(file=r[7], filt=r[4], mjd=m, lam=lam, ra=[x[0] for x in pp], dec=[x[1] for x in pp])
L = sorted(out.values(), key=lambda r: r['mjd']); json.dump(L, open('/home/user/data/fu/review_s6/misc/ps1list.json', 'w')); import collections
print(len(L), 'warps', collections.Counter(r['filt'] for r in L), 'nights', len(set(int(r['mjd']) for r in L)), 'years', collections.Counter(int(2010 + (r['mjd'] - 55197) / 365.25) for r in L))
