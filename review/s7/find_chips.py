"""For each exposure of the rounded image list: which chip holds the place, in which viewer layer."""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import fetch
from concurrent.futures import ThreadPoolExecutor
L = json.load(open(HERE + 'image_list_rounded.json'))
def one(e):
    k = e['exposure'][:17]
    for layer in ('ls-dr10', 'ls-dr11'):
        for extra in ({}, {'cut': ''}):
            try: t = fetch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f"{e['ra']:.5f}", dec=f"{e['dec']:.5f}", layer=layer, **extra), tries=2).text
            except Exception as ex: continue
            rows = re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})', t, re.S)
            for r in rows:
                if r[6] == k: return (k, r[2], int(r[0]), r[1], layer, (e['ra'], e['dec'])), (int(r[4]), int(r[5]), 'cut' in extra)
    return None, None
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
ims = []
for e, (im, info) in zip(L, R):
    print(e['exposure'][:17], e['filter'], e['exptime'], '->', im and (im[2], im[3], im[4]), info, flush=True)
    if im: ims.append(im)
json.dump(ims, open('/home/user/work-r/s7/out/images.json', 'w'))
