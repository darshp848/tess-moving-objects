"""Listed asteroids (IMCCE SkyBoT, station 645) on SDSS fields near a given field: extrapolates the scan along its great circle.
time_list.py WORK run-camcol-field HALFRANGE  -> WORK/w/ast_RUN.json"""
import sys, json, time, numpy as np, requests, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
W, F, R = sys.argv[1], sys.argv[2], int(sys.argv[3]); run, cc, f0 = map(int, F.split('-')); h = fits.getheader(f'{W}/old/sdss-{F}-r.fits'); w = WCS(h); T0 = h['TAI'] / 86400 - 32 / 86400 + 2400000.5 - 27 / 86400
def one(k):
    y = 744 + 1361 * k; ra, de = w.wcs_pix2world([[1024, y]], 0)[0]; jd = T0 + y * .02633 / 86400; e = ''
    for i in range(4):
        try:
            t = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': f'{jd:.6f}', '-ra': f'{ra:.5f}', '-dec': f'{de:.5f}', '-rs': 520, '-mime': 'text', '-output': 'basic', '-observer': '645'}, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=60).text; break
        except Exception as x: t = ''; time.sleep(3 * (i + 1))
    o = []
    for l in t.split('\n'):
        c = [q.strip() for q in l.split('|')]
        if len(c) < 11 or l[0] == '#': continue
        s = lambda q: (lambda a: (-1 if q[0] == '-' else 1) * (abs(a[0]) + a[1] / 60 + a[2] / 3600))([float(v) for v in q.split()])
        a, d = s(c[2]) * 15, s(c[3]); x, yy = w.wcs_world2pix([[a, d]], 0)[0]; yy -= 1361 * k
        if 15 < x < 2033 and 0 <= yy < 1489: o.append(dict(field=f0 + k, num=c[0], name=c[1], V=float(c[5]), err=float(c[6]), rate=[float(c[8]), float(c[9])], x=round(float(x), 1), y=round(float(yy), 1), cls=c[4], jd=jd))
    return o, bool(t)
with ThreadPoolExecutor(3) as p: r = list(p.map(one, range(-R, R + 1)))
A = [a for q, _ in r for a in q]; json.dump(A, open(f'{W}/w/ast_{run}.json', 'w'), indent=0); print(run, 'fields', len(r), 'answered', sum(k for _, k in r), 'listed', len(A), 'V<20.8 numbered err<0.5:', len([a for a in A if a['V'] < 20.8 and a['num'] != '-' and a['err'] < .5]))
