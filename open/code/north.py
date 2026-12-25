"""BASS and MzLS exposures (Legacy Surveys DR9 north, public viewer) whose chip holds the place of a fitted orbit. Lists only. north.py OBS.json SIGNAL OUT.json FROM TO"""
import sys, json, re, numpy as np, cloud, orbfit, decam; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
obs = [tuple([*o[:4], np.array(o[4]) if isinstance(o[4], list) else o[4]]) for o in json.load(open(sys.argv[1]))]; C = cloud.Cloud(sys.argv[2], n=4000, span=80); f = orbfit.fit(C, obs); print('chi2 %.1f' % f['chi'], f['el'], f['res'], flush=True)
G = np.arange(Time(sys.argv[4]).mjd, Time(sys.argv[5]).mjd, 3.); W = orbfit.where(f, list(G), ['bok'] * len(G), n=300)
def one(i):
    try: t = decam.get(decam.LV + 'exposures/', params=dict(ra=f'{W[i][0]:.5f}', dec=f'{W[i][1]:.5f}', layer='ls-dr9-north'), tries=2).decode()
    except RuntimeError as e: return [('fail', str(e))]
    o = []
    for c, tel, b, rest in re.findall(r'/viewer/ccd/ls-dr9-north/([\w-]+)\.xhtml[^>]*>(\S+) (\w+) (.*?)(?=/viewer/ccd/|\Z)', t, re.S):
        m = re.search(r'MJD ([\d.]+)', rest); s = re.search(r'([\d.]+) sec', rest)
        if m: o.append((c, b, float(m[1]), float(s[1]) if s else 0.))
    return sorted(set(o))
if len(sys.argv) > 6: i = 0; t = decam.get(decam.LV + 'exposures/', params=dict(ra='109.28', dec='50.30', layer='ls-dr9-north')).decode(); print(t[:200], re.findall(r'/viewer/ccd/[^"]*', t)[:4], len(t))
with ThreadPoolExecutor(4) as ex: L = list(ex.map(one, range(len(G))))
bad = sum(bool(l) and l[0][0] == 'fail' for l in L); print('dates', len(G), 'failed', bad, 'exposures seen', sum(len(l) for l in L), L[len(L) // 2][:2]); near = {}
for g, l in zip(G, L):
    for q in l:
        if q[0] != 'fail' and abs(q[2] - g) < 12: near[q[0]] = q
K = sorted(near.values(), key=lambda q: q[2]); P = orbfit.where(f, [k[2] for k in K], ['bok' if '90p' in k[0] else 'mosaic' for k in K], n=300) if K else []; out = [dict(chip=k[0], band=k[1], mjd=k[2], exp=k[3], ra=float(p[0]), dec=float(p[1]), sig=[round(float(p[2]), 2), round(float(p[3]), 2)]) for k, p in zip(K, P)]; json.dump(out, open(sys.argv[3], 'w'), indent=0)
for o in out: print(o)
