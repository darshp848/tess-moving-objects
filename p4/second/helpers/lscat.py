"""Legacy Surveys DR10 catalogue sources within 3 arcsec of every source of S/N 5 or more. Writes lscat.json."""
import os, json, io, time, requests, numpy as np
from astropy.io import fits
B = os.path.dirname(os.path.abspath(__file__)); H = {'User-Agent': 'astro-research-client/1.0'}; out = []
for p in json.load(open(B + '/others.json')):
    s = p['s']; d = 20 / 3600.; c = np.cos(np.radians(s['dec'])); o = 'query failed'
    for t in range(4):
        try:
            r = requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits', params=dict(ralo=s['ra'] - d / c, rahi=s['ra'] + d / c, declo=s['dec'] - d, dechi=s['dec'] + d), headers=H, timeout=60)
            if r.status_code == 200 and r.content[:6] == b'SIMPLE':
                h = fits.open(io.BytesIO(r.content)); T = h[1].data; o = []
                n = {x.lower(): x for x in T.names} if T is not None else {}
                for q in (T if T is not None else []):
                    sep = np.hypot((q[n['ra']] - s['ra']) * c, q[n['dec']] - s['dec']) * 3600
                    if sep <= 3: o.append(dict(sep=round(float(sep), 2), type=str(q[n['type']]), **{b: (round(float(22.5 - 2.5 * np.log10(q[n['flux_' + b]])), 2) if q[n['flux_' + b]] > 0 else None) for b in 'griz' if 'flux_' + b in n}, nobs={b: int(q[n['nobs_' + b]]) for b in 'griz' if 'nobs_' + b in n}))
                break
        except Exception as ex: o = 'query failed ' + repr(ex)[:80]
        time.sleep(4)
    out.append(dict(id=p['id'], ra=s['ra'], dec=s['dec'], ls=sorted(o, key=lambda x: x['sep']) if isinstance(o, list) else o)); print(p['id'], s['ra'], s['dec'], s['sn'], s['mag_gaiaG_scale'], out[-1]['ls'], flush=True); time.sleep(.3)
json.dump(out, open(B + '/lscat.json', 'w'), indent=1)
