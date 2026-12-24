"""List Legacy Surveys viewer exposures at the predicted place for each named image."""
import sys, re, json, time, requests, numpy as np
from astropy.time import Time
sys.path.insert(0, '/home/user/tess-moving-objects/review/peak3')
import orbit
UA = {'User-Agent': 'astro-research-client/1.0'}
NAMES = ['c4d_170316_070319 z', 'c4d_170329_051349 g', 'c4d_170329_051504 r', 'c4d_170522_013310 g', 'c4d_180214_080406 r',
         'c4d_180314_062626 r', 'c4d_180314_062753 g', 'c4d_210220_090216 i', 'c4d_210601_010217 i', 'c4d_210601_010557 i', 'c4d_240401_040000 i']
def get(url, params=None, timeout=90):
    for k in range(4):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200: return r
        except Exception as e: err = e
        time.sleep(3 * (k + 1))
    return None
def name_jd(n):
    d, t = n.split('_')[1:3]
    return Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}', scale='utc').jd
if __name__ == '__main__':
    layers = sys.argv[1:] or ['ls-dr10']
    out = {}
    for s in NAMES:
        n, f = s.split(); jd = name_jd(n); ra, de, r = orbit.predict(jd)
        for layer in layers:
            g = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra[0]:.5f}', dec=f'{de[0]:.5f}', layer=layer))
            if g is None: print(n, layer, 'no answer'); continue
            t = g.text
            rows = re.findall(r'/viewer/ccd/' + layer + r'/(decam-\d+-\w+)\.xhtml[^>]*>([^<]*)</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?\((decam/[^ ]*?(c4d_\d{6}_\d{6})[^ ]*) \[(\d+)\]\)', t, re.S)
            rows = sorted(set(rows))
            me = [q for q in rows if q[6][:10] == n[:10]]
            print(n, f, 'pred %.5f %.5f' % (ra[0], de[0]), layer, 'listed', len(rows), 'same night:', me, flush=True)
            out[n + '|' + layer] = dict(pred=[ra[0], de[0]], rows=rows)
    json.dump(out, open('/home/user/work-r/peak3/listing_' + '_'.join(layers) + '.json', 'w'), indent=0)
