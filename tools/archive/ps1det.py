"""Pan-STARRS1 DR2 single-epoch detections around the predicted place of every PS1 exposure (list from the warp service). python ps1det.py ORBIT.json OUT.json"""
import sys, json, io, csv, numpy as np, ls1, places, eph, fit
from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); q = fit.draw(np.array(o['state']), np.array(o['cov']), 200); T = np.arange(2455000., 2457100., 1.) + .9; F = eph.integrate(q, o['epoch'], T[0] - 5, T[-1] + 5); R, D = eph.sky(F, T, 'F51'); t = eph.utc2tdb(T); su = eph.body(10, t) - eph.observer(T); su /= np.linalg.norm(su, axis=1)[:, None]
u = np.array([np.cos(np.radians(D[0])) * np.cos(np.radians(R[0])), np.cos(np.radians(D[0])) * np.sin(np.radians(R[0])), np.sin(np.radians(D[0]))]).T; I = np.where(np.degrees(np.arccos((u * su).sum(1))) > 60)[0]
# exposures: warp list every 0.15 deg of motion
W = {}; pts = []; last = None
for i in I:
    if last is None or np.hypot((R[0, i] - last[0]) * .92, D[0, i] - last[1]) > .15: last = (R[0, i], D[0, i]); pts.append(last)
def wl(p):
    r = ls1.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', dict(ra=f'{p[0]:.5f}', dec=f'{p[1]:.5f}', type='warp', filters='grizy')).text.splitlines(); h = r[0].split(); return [dict(zip(h, x.split())) for x in r[1:]]
with ThreadPoolExecutor(4) as ex:
    for L in ex.map(wl, pts):
        for x in L: W[(x['filter'], x['mjd'], x['ra'], x['dec'])] = x
print('warp list places', len(pts), 'exposures', len(W), flush=True); ex_ = []
for (f, m, _, _), x in W.items():
    i = int(np.argmin(abs(T - float(m) - 2400000.5)))
    if i in set(I) and abs(T[i] - float(m) - 2400000.5) < .6 and np.hypot((float(x['ra']) - R[0, i]) * .92, float(x['dec']) - D[0, i]) < .16: ex_.append((float(m), f))
ex_ = sorted(set(ex_)); nights = sorted({int(m) for m, _ in ex_}); print('exposures on dates when the object is near', len(ex_), 'nights', len(nights)); out = []
def det(n):
    m = np.mean([a for a, _ in ex_ if int(a) == n]) + 2400000.5; r, d = (v[:, 0] for v in eph.sky(F, [m], 'F51')); r0, d0, c = eph.cov(r, d); rad = min(3 * np.sqrt(np.linalg.eigvalsh(c).max()) / 3600 + .02, .12)
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv', dict(ra=f'{r0:.5f}', dec=f'{d0:.5f}', radius=f'{rad:.5f}', pagesize=50000, columns='[objID,detectID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,psfQfPerfect,zp,expTime,airMass,psfMajorFWHM,infoFlag]')).text
    return n, r0, d0, rad, list(csv.DictReader(io.StringIO(t)))
if len(sys.argv) > 3: json.dump([(n, [f for a, f in ex_ if int(a) == n]) for n in nights], open(sys.argv[2], 'w')); sys.exit()
with ThreadPoolExecutor(4) as ex:
    for n, r0, d0, rad, L in ex.map(det, nights): out.append(dict(night=n, ra=r0, dec=d0, rad=rad, exposures=[(a, f) for a, f in ex_ if int(a) == n], det=L)); print(n, round(r0, 4), round(d0, 4), f'{rad * 3600:.0f}"', [f for a, f in ex_ if int(a) == n], len(L), sum(int(float(x['obsTime'])) == n for x in L), flush=True)
json.dump(out, open(sys.argv[2], 'w'))
