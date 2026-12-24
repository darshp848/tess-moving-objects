"""For each DECam exposure listed by SSOIS (2018 on): is it in the Legacy viewer (ls-dr10, ls-dr11) at the predicted place?"""
import json, re, numpy as np, orb, arch
from concurrent.futures import ThreadPoolExecutor
RX = re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')
Z = np.load('/home/user/pairA_data/cloud.npz'); X, V = Z['X'][::10], Z['V'][::10]
R = sorted([r for r in json.load(open('/home/user/pairA_data/lists/ssois.json')) if r['archive'] == 'decam' and r['mjd'] > 56200], key=lambda r: r['mjd']); tt, O = orb.ctio(np.array([r['mjd'] for r in R]) + 2400000.5); a, d, D = orb.seen(X, V, tt, O); a = np.median(a, 0); d = np.median(d, 0)
def one(q):
    j, lay = q; s = arch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{a[j]:.5f}', dec=f'{d[j]:.5f}', layer=lay), timeout=60).text; L = [m.groups() for m in RX.finditer(re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', s)))]
    return j, lay, len(L), [(m[1], m[2], m[3], m[5], m[6], m[7]) for m in L if abs(float(m[8]) - R[j]['mjd']) < .02], max([float(m[8]) for m in L] or [0])
with ThreadPoolExecutor(2) as ex:
    for j, lay, n, L, mx in ex.map(one, [(j, l) for j in range(len(R)) for l in ('ls-dr10', 'ls-dr11')]): print(R[j]['image'][:17], '%.5f' % R[j]['mjd'], R[j]['filt'], lay, 'listed there', n, 'latest', mx, L, flush=True)
