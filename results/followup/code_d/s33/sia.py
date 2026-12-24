"""DECam exposures of January 2021 in the NOIRLab Data Lab at the predicted places, and which CCD holds the cloud. No pixels are looked at."""
import run, re, json, pickle, numpy as np
from zs import D0, f
import archives as A
h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); C = f.Cloud(S, 3000, -60, 60, h=2.); m0 = C.T0 - 2400000.5; out = {}
for d in (20.97, 21.06, 31.):
    ra, de, L, W = C.middle(m0 + d, 'decam'); print(d, round(ra, 5), round(de, 5), 'region', round(L, 2), round(W, 2))
    for sz in ('0.01',):
        t = A.get('https://datalab.noirlab.edu/sia/calibrated_all', dict(POS=f'{ra:.6f},{de:.6f}', SIZE=sz), timeout=120).text; fl = re.findall(r'<FIELD[^>]*?name="([^"]*)"', t) or re.findall(r'<FIELD[^>]*?ID="([^"]*)"', t)
        for r in re.findall(r'<TR>(.*?)</TR>', t, re.S):
            q = dict(zip(fl, [v.replace('&amp;', '&') for v in re.findall(r'<TD>(.*?)</TD>', r, re.S)])); ref = (re.search(r'siaRef=([^&]*)&extn=(\d+)', q.get('access_url', '')) or [0, '', ''])
            if re.search(r'c4d_2101(21|31)', ref[1]): out[ref[1] + ':' + ref[2]] = (d, q.get('prodtype'), q.get('obs_bandpass'), q.get('exptime'))
for k, v in sorted(out.items()): print(k, v)
print('fields', fl[:40]); json.dump(out, open(D0 / 'sia.json', 'w'))
