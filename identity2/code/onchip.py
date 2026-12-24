"""Which CCDs held the object: 90Prime names carry the date (MJD - 50000); Mosaic3 exposure numbers are turned into dates with the viewer's page of the exposure. onchip.py NAME PRIOR LEGACY.json OUT.json"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A[:2] + ['-']
import json, re, numpy as np, legacy
J = json.load(open(A[2]))['ccds']
def inside(ra, de, poly, pad=0.):
    p = np.array(poly); x = (p[:, 0] - ra) * np.cos(np.radians(de)); y = p[:, 1] - de; s = [(x[i] * y[(i + 1) % 4] - x[(i + 1) % 4] * y[i]) for i in range(4)]; return all(v > 0 for v in s) or all(v < 0 for v in s)
grid = np.arange(2456600.5, 2460400, 1.); ra, de, se, sn = legacy.place(grid)
def ismos(): return [k for k in J if k.startswith('mosaic')]
hit = []
for k, v in J.items():
    if k.startswith('90prime'):
        m = 50000 + int(k.split()[1][:4]); i = int(round(m + 2400000.5 - grid[0])); r = [inside(ra[i] + f * (ra[i + 1] - ra[i]), de[i] + f * (de[i + 1] - de[i]), v['poly']) for f in (0, .25, .5, .75, 1)]
        if any(r): hit.append(dict(ccd=k, layer=v['layer'], mjd_day=m, share=sum(r) / 5, date=str(np.datetime64('1858-11-17') + m), sig=[float(se[i]), float(sn[i])], place=[float(ra[i]), float(de[i])]))
# Mosaic3: any time in 2015 to 2018 at which the place was on the CCD
mos = []
for k in ismos():
    v = J[k]; p = np.array(v['poly']); d = np.where((abs((ra - p[:, 0].mean()) * np.cos(np.radians(de))) < .25) & (abs(de - p[:, 1].mean()) < .25))[0]; t = [int(i) for i in d if inside(ra[i], de[i], v['poly']) and 57000 < grid[i] - 2400000.5 < 58300]
    if t: mos.append(dict(ccd=k, layer=v['layer'], exp=int(k.split()[1].split('-')[0]), mjd_windows=[grid[t[0]] - 2400000.5, grid[t[-1]] - 2400000.5]))
print('90Prime CCDs that held the place:', len(hit)); [print('  ', h['ccd'], h['date'], 'share', h['share'], 'sigma %.0f x %.0f"' % tuple(h['sig'])) for h in hit]; print('Mosaic3 CCDs on the path at some time:', len(mos), sorted({m['exp'] for m in mos})[:40]); json.dump(dict(prime=hit, mosaic=mos), open(A[3], 'w'), indent=0)
