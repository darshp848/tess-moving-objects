"""Exposure lists of the Legacy Surveys viewer (ls-dr10, ls-dr11) along the predicted path, one point every 3 days."""
import sys, re, json, numpy as np, time; import orb, arch
from concurrent.futures import ThreadPoolExecutor
Z = np.load('/home/user/pairE_data/cloud3.npz'); X, V = Z['X'][::20], Z['V'][::20]; t0, t1, st, out = float(sys.argv[1]), float(sys.argv[2]), 3., sys.argv[3]
T = np.arange(t0, t1, st); tt, O = orb.ctio(T + 2400000.5); a, d, D = orb.seen(X, V, tt, O); a = np.median(a, 0); d = np.median(d, 0)
RX = re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')
def one(a_):
    j, lay = a_
    try: s = arch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{a[j]:.5f}', dec=f'{d[j]:.5f}', layer=lay), timeout=60, tries=1).text
    except Exception as e: return j, lay, str(e)[:80]
    s = re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', s)); return j, lay, [m.groups() for m in RX.finditer(s)]
R = {}; bad = 0; n = 0; last = time.time()
with ThreadPoolExecutor(4) as ex:
    for j, lay, r in ex.map(one, [(j, l) for j in range(len(T)) for l in ('ls-dr10', 'ls-dr11')]):
        n += 1
        if isinstance(r, str): bad += 1; print('failed', T[j], lay, r, flush=True); continue
        for m in r:
            if abs(float(m[8]) - T[j]) < 4: R.setdefault(m[7][:17], dict(cam=m[0], filt=m[1], expnum=m[2], ccd=m[3], exptime=float(m[4]), name=m[7], mjd=float(m[8]), lay=[], near=[]))['lay'].append(lay); R[m[7][:17]]['near'].append((round(float(T[j]), 1), int(m[5]), int(m[6]), m[3]))
        if time.time() - last > 30: last = time.time(); print(n, 'of', 2 * len(T), len(R), 'exposures', flush=True)
for r in R.values(): r['lay'] = sorted(set(r['lay']))
json.dump(dict(exposures=R, failed=bad, asked=n), open(out, 'w'), indent=0); print('done', n, 'asked', bad, 'failed', len(R), 'exposures')
for k, r in sorted(R.items(), key=lambda q: q[1]['mjd']): print(k, r['name'], '%.5f' % r['mjd'], r['filt'], r['exptime'], r['lay'], r['near'][:2])
