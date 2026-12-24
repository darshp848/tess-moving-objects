"""Exact times of the exposures that held the place: the viewer's exposure page, asked at the predicted place. exptimes.py NAME PRIOR ONCHIP.json LEGACY.json OUT"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A[:2] + ['-']
import json, re, time, numpy as np, requests, legacy
from concurrent.futures import ThreadPoolExecutor
from onchip_lib import inside
O = json.load(open(A[2])); J = json.load(open(A[3]))['ccds']; SES = requests.Session()
ask = {(round(h['mjd_day'] + .3, 1), h['layer']) for h in O['prime']} | {(round(np.mean(m['mjd_windows']) / 3) * 3., m['layer']) for m in O['mosaic']}; pages = []
for mjd, lay in ask: ra, de, _, _ = legacy.place(mjd + 2400000.5); pages.append((float(ra[0]), float(de[0]), lay))
pages = sorted({(round(a * 25) / 25, round(b * 25) / 25, l) for a, b, l in pages}); print(len(pages), 'pages')
def one(p):
    for k in range(5):
        try:
            r = SES.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=p[0], dec=p[1], layer=p[2]), timeout=60)
            if r.ok: return p[2], re.sub('<[^>]*>', ' ', r.text)
        except requests.RequestException: pass
        time.sleep(2)
    return p[2], ''
R = {}
with ThreadPoolExecutor(4) as ex:
    for lay, t in ex.map(one, pages):
        for m in re.finditer(r'CCD\s+(\S+)\s+(\w)\s+(\d+)\s+(CCD\d|\w+)\s*,\s*([\d.]+) sec.*?\(\s*(\S+?\.fits\.fz)\s*\[(\d+)\].*?observed (\S+) @ (\S+) = MJD ([\d.]+)', t, re.S): R[f'{m[1]} {m[3]}-{m[4]}-{m[2]}'] = dict(layer=lay, filt=m[2], exptime=float(m[5]), file=m[6], ext=int(m[7]), mjd=float(m[10]))
hit = []
for k, v in R.items():
    if k not in J: continue
    mid = v['mjd'] + v['exptime'] / 2 / 86400; ra, de, se, sn = legacy.place(mid + 2400000.5)
    if inside(ra[0], de[0], J[k]['poly']): hit.append(dict(ccd=k, **v, mid=mid, ra=float(ra[0]), dec=float(de[0]), sig=[round(float(se[0]), 1), round(float(sn[0]), 1)]))
hit.sort(key=lambda h: h['mid']); print(len(R), 'exposures with times;', len(hit), 'held the place'); [print('  ', h['ccd'], str(np.datetime64('1858-11-17') + int(h['mid'])), h['exptime'], 's', h['file'].split('/')[-1], '%.5f %+.5f' % (h['ra'], h['dec']), h['sig']) for h in hit]; json.dump(hit, open(A[4], 'w'), indent=0); json.dump(R, open(A[4].replace('exp_', 'times_'), 'w'))
