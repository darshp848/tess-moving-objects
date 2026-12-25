"""Known asteroids (SkyBoT) on the chip of every image, for the time test. python sky.py FOLDER headers.json OUT.json"""
import sys, json, time, requests, warnings, numpy as np; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
D, HJ, O = sys.argv[1:]; H = json.load(open(HJ)); out = json.load(open(O)) if __import__('os').path.exists(O) else {}
for r in H:
    k = r['object'] + '_' + r['image']
    if k in out: continue
    h = fits.open(f'{D}/{k}.fits'); x = [y for y in h if y.data is not None and y.data.ndim == 2][0]; w = WCS(x.header); ny, nx = x.data.shape; c = w.all_pix2world(nx / 2, ny / 2, 0); e = w.all_pix2world(0, 0, 0); rad = max(np.hypot((c[0] - e[0]) * np.cos(np.radians(c[1])), c[1] - e[1]) + .01, .2 if r['arcs']['stn'] == 'T14' else 0)
    try:
        q = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': f"{Time(r['middle_utc']).jd:.7f}", '-ra': float(c[0]), '-dec': float(c[1]), '-rd': float(rad), '-mime': 'text', '-output': 'object', '-loc': r['arcs']['stn'], '-filter': 1, '-objFilter': '111', '-from': 'python-client'}, timeout=55); T = [l.split('|') for l in q.text.splitlines() if l and l[0] != '#']
    except Exception as ex: print(k, repr(ex)[:80]); continue
    out[k] = dict(center=[float(c[0]), float(c[1])], radius=float(rad), bodies=[[y.strip() for y in t] for t in T]); json.dump(out, open(O, 'w')); print(k, q.status_code, len(T), [(t[0].strip(), t[1].strip(), t[5].strip()) for t in T if len(t) > 5 and t[5].strip() and float(t[5]) < 21.3][:9], flush=True); time.sleep(.5)
