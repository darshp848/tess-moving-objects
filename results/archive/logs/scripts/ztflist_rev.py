"""List every ZTF image from IRSA that may hold the object: one query per 6-day block at the predicted place (no pixels). python ztflist.py NAME OUT.json"""
import sys, json, csv, io, time, requests, numpy as np, os, threading, eph
from concurrent.futures import ThreadPoolExecutor
nm, out = sys.argv[1:3]; o = json.load(open(os.environ.get('ST0', eph.ROOT + '/results/archive/start_states.json')))[nm]; f = eph.integrate([o['state']], o['epoch'], 2458100, 2461400)
T = np.arange(2458180., 2461398., 6.); ra, de = (v[0] for v in eph.sky(f, T, 'I41')); t = eph.utc2tdb(T); su = eph.body(10, t) - eph.observer(T); su /= np.linalg.norm(su, axis=1)[:, None]; u = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]).T
el = np.degrees(np.arccos((u * su).sum(1))); I = [i for i in range(len(T)) if el[i] > 55][::-1][:85]; got = json.load(open(out)) if os.path.exists(out) else {}; L = threading.Lock(); t0 = time.time(); n = [0]
def one(i):
    if str(i) in got: return
    for k in range(10):
        try:
            r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra[i]:.5f},{de[i]:.5f}', ct='csv', WHERE=f'obsjd>{T[i] - 3.001:.3f} AND obsjd<{T[i] + 3.001:.3f}'), timeout=(15, 60))
            if r.ok and 'obsjd' in r.text[:2000]:
                v = [[f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_{x['imgtypecode']}_q{x['qid']}", float(x['obsjd']), float(x['exptime']), float(x['seeing']), float(x['maglimit']), int(x['infobits']), [float(x[a]) for a in ('ra1', 'dec1', 'ra2', 'dec2', 'ra3', 'dec3', 'ra4', 'dec4')], x['ipac_pub_date'][:10]] for x in csv.DictReader(io.StringIO(r.text))]
                with L:
                    got[str(i)] = v; n[0] += 1
                    if n[0] % 20 == 0: json.dump(got, open(out, 'w')); print(time.strftime('%H:%M:%S'), n[0], 'of', len(I), sum(map(len, got.values())), 'images', flush=True)
                return
        except requests.RequestException: pass
        time.sleep(1 + k)
with ThreadPoolExecutor(2) as ex: list(ex.map(one, I))
json.dump(got, open(out, 'w')); print('done', len(got), 'of', len(I), 'blocks', sum(map(len, got.values())), 'images; no answer:', [i for i in I if str(i) not in got], flush=True)
