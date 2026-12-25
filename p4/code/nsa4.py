"""Data Lab image service, one question per 15 days along the path (2012.7 on: DECam; before: other cameras every 15 days too): single images that hold P4's place within 8 days.  -> S/q/l4_sia.json"""
import io, os, sys, json, time, warnings, requests, numpy as np; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor; from astropy.io.votable import parse_single_table; from astropy.time import Time; import lists4 as l
def f(i):
    e = ''
    for k in range(3):
        try: r = requests.get('https://datalab.noirlab.edu/sia/nsa', params=dict(POS=f"{l.RA[i]:.5f},{l.DE[i]:.5f}", SIZE=.01, VERB=3, MAXREC=8000), headers={'User-Agent': 'python-client'}, timeout=60); t = parse_single_table(io.BytesIO(r.content)).to_table(); break
        except Exception as x: e = repr(x)[:90]; time.sleep(4)
    else: return i, e
    o = []
    for x in t:
        d = str(x['date_obs'])
        if d[:2] in ('19', '20') and abs(Time(d).mjd + 2400000.5 - l.JD[i]) <= 8 and str(x['prodtype']).startswith('image'): o.append({k: str(x[k]) for k in ('date_obs', 'obs_bandpass', 'exptime', 'prodtype', 'proctype', 'access_url', 'proposal_id', 'telescope_name', 'instrument_name') if k in t.colnames})
    return i, o
if __name__ == '__main__':
    out = []; err = []; n = 0; I = [i for i in range(len(l.JD)) if l.JD[i] > 2456150 and 45 < abs((l.RA[i] - np.degrees(np.arctan2(*(lambda s: (s[1], s[0]))(-l.core.earth(np.array([l.JD[i]]))[0]))) + 180) % 360 - 180)]
    with ThreadPoolExecutor(4) as p:
        for i, r in p.map(f, I):
            n += 1
            if isinstance(r, str): err.append((i, r))
            else: out += r
            if n % 20 == 0: print(n, len(I), len(out), len(err), flush=True); json.dump(out, open(l.S + '/q/l4_sia.json', 'w'))
    json.dump(out, open(l.S + '/q/l4_sia.json', 'w')); print('done', len(I), len(out), err[:3])
