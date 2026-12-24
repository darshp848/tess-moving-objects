"""Download the A8 cutouts (three sums). Image lists: saved lists of the published work. Centres: places in those lists."""
import json, time, net
from concurrent.futures import ThreadPoolExecutor
S = net.LEAD + 'results/records/scratch/s2/'
J = []
for k, f, lo, hi, half, p in (('2018', 'ssois0', -16.5, 16.5, 145, 1), ('2021', 'z21', 1000, 1300, 145, 0), ('2020', 'z20', 600, 900, 205, 0)):
    for r in json.load(open(S + f + '.json')):
        if r['archive'] == 'ztf' and lo <= r['day'] <= hi: J.append((r, half, 0)); p and J.append((r, half, 1))
def one(j):
    r, h, p = j
    try: net.psf(r['image']) if p else net.diff(r['image'], r['ra'], r['dec'], h); return 1
    except Exception as e: return r['image'][:30] + ' ' + str(e)[:70]
t = time.time(); n = b = 0
with ThreadPoolExecutor(4) as ex:
    for z in ex.map(one, J):
        n += 1
        if z != 1: b += 1; print(z, flush=True)
        if n % 20 == 0: print(n, len(J), 'bad', b, round(time.time() - t), 's', flush=True)
print('done', n, 'bad', b, round(time.time() - t), 's')
