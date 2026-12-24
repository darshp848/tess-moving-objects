"""List Pan-STARRS1 warps (single-epoch images) that hold the peak 4 place at their own date. Names and dates only, no pixels.
Track: final orbit of peak4_orbit.json, carried back to 2009 (used only to say where to look)."""
import json, time, numpy as np, requests, eph
from concurrent.futures import ThreadPoolExecutor
W = '/home/user/work-r/peak4/'
J = json.load(open('../../results/followup/peak4_orbit.json')); O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2454900, 2457200)
D = np.arange(2455000.5, 2457100, 4.); tdb, ob = eph.observer(D, None); ra, de, _ = O.seen(tdb, ob)
u = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]; sun = eph.body(10, tdb).T - ob
el = np.degrees(np.arccos((u * sun).sum(1) / np.linalg.norm(sun, axis=1))); S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
def one(i):
    if el[i] < 50: return i, []
    for k in range(5):
        try:
            r = S.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', params=dict(ra=f'{ra[i]:.5f}', dec=f'{de[i]:.5f}', type='warp,warp.wt,warp.mask'), timeout=(10, 60))
            if r.ok and r.text.startswith('projcell'): return i, [l.split() for l in r.text.strip().split('\n')[1:]]
        except requests.RequestException: pass
        time.sleep(3 + 2 * k)
    return i, None
out = {}; bad = []
with ThreadPoolExecutor(4) as ex:
    for n, (i, L) in enumerate(ex.map(one, range(len(D)))):
        if L is None: bad.append(float(D[i])); continue
        for l in L:
            mjd = float(l[5])
            if abs(mjd + 2400000.5 - D[i]) <= 2.01: out[l[8]] = dict(projcell=int(l[0]), subcell=int(l[1]), filt=l[4], mjd=mjd, type=l[6], file=l[7], badflag=l[9])
        if n % 50 == 0: print(time.strftime('%H:%M:%S'), n, len(D), len(out), flush=True)
json.dump(sorted(out.values(), key=lambda x: x['mjd']), open(W + 'ps1_list.json', 'w')); print('done', len(out), 'no answer', bad)
import collections; print(collections.Counter((x['type'], x['filt']) for x in out.values()))
