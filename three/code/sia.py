"""Single images in the NOIRLab archive that hold an object's place on its own night (Data Lab image service; only the list, no pixels).
sia.py ORBITS.json OUT.json OBJ:date ..."""
import sys, io, os, warnings, requests, json, time, numpy as np; warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor; import ours
O = json.load(open(sys.argv[1])); KEYS = ('date_obs', 'obs_bandpass', 'exptime', 'prodtype', 'proctype', 'access_url', 'proposal_id', 'im_scale', 'fwhm')
def rows(ra, de, size=.01):
    e = ''
    for k in range(3):
        try: r = requests.get('https://datalab.noirlab.edu/sia/nsa', params=dict(POS=f"{ra:.5f},{de:.5f}", SIZE=size, VERB=3, MAXREC=8000), headers={'User-Agent': 'python-client'}, timeout=30); t = parse_single_table(io.BytesIO(r.content)).to_table(); return [{k: str(x[k]) for k in KEYS} for x in t]
        except Exception as x: e = repr(x)[:80]; time.sleep(3)
    return e
def f(a):
    o, d = a.split(':', 1); m = Time(d).mjd; q = ours.place(O[o], [Time(d).jd], 'W84')[0]; r = rows(q['ra'], q['dec'])
    if isinstance(r, str): return a, r, 0
    return a, [z for z in r if z['date_obs'][:2] in ('19', '20') and abs(Time(z['date_obs']).mjd - m) < .6], len(r)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as p: R = list(p.map(f, sys.argv[3:]))
    old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else []; json.dump(old + R, open(sys.argv[2], 'w'), indent=0)
    for a, z, n in R:
        print(a, z if isinstance(z, str) else f'{len(z)} on the night of {n}')
        for x in sorted(z, key=lambda x: (x['proctype'], x['date_obs'])) if not isinstance(z, str) else []:
            if x['prodtype'] in ('image', 'image1') : print('   ', x['date_obs'][:19], x['obs_bandpass'][:12], x['exptime'], x['proctype'], x['prodtype'], x['access_url'].split('siaRef=')[1].split('&POS')[0], x['proposal_id'])
