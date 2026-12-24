"""Step 5: all Legacy Survey DR10 DECam exposures whose chip holds my predicted place at the exposure time. Queries the viewer's exposure list along the path (1.5 day steps, solar elongation > 50 deg), 3 at a time."""
import json, re, numpy as np, requests, orb, time
from astropy.time import Time
from astropy.coordinates import get_sun, SkyCoord
import astropy.units as u
from concurrent.futures import ThreadPoolExecutor
UA = {'User-Agent': 'research-script/1.0'}
f2 = json.load(open('fit2.json')); t0 = f2['t0']; d11 = orb.load_normal(11); obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
S = np.load(orb.D + 'samples_joint.npy'); rng = np.random.default_rng(2); S = S[rng.choice(len(S), 400, replace=False)]; par = np.vstack([f2['par'], S[:, :6]])
mjd = np.arange(58100.0, 59500.0, 2.0)  # December 2017 to October 2021 only: the first run over 2013-2022 was too slow (under 100 queries in 6 minutes); tt = mjd + 2400000.5 - 2457000 + 69.184 / 86400
tt = mjd + 2400000.5 - 2457000 + 69.184 / 86400
P = orb.Prop(t0, tt.min() - 5, tt.max() + 5, h=4.0).run(orb.state_from(par, t0, obs0))
ra, dec, dist, rh = P.observe(tt, orb.earth(tt))
sun = get_sun(Time(mjd, format='mjd')); el = SkyCoord(ra[:, 0], dec[:, 0], unit='deg').separation(SkyCoord(sun.ra, sun.dec)).deg
idx = np.where(el > 60)[0]; print('dates to query', len(idx), flush=True)
pat = re.compile(r'CCD\s+decam\s+(\w)\s+(\d+)\s+(\w+)\s*,\s*([\d.]+)\s*sec.*?\(x,y ~ (-?\d+),(-?\d+)\).*?MJD ([\d.]+)\).*?proposal id ([\w-]+)', re.S)
def q(i):
    for trial in range(3):
        try:
            r = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=round(float(ra[i, 0]), 5), dec=round(float(dec[i, 0]), 5), layer='ls-dr10'), headers=UA, timeout=90)
            if r.status_code == 200: return i, pat.findall(re.sub(r'<[^>]+>', ' ', r.text))
        except Exception as e: pass
        time.sleep(2)
    return i, None
hits = {}; fail = 0; done = 0
with ThreadPoolExecutor(3) as pool:
    for i, ex in pool.map(q, idx):
        done += 1
        if ex is None: fail += 1; continue
        for e in ex:
            T = float(e[6])
            if abs(T - mjd[i]) <= 1.01: hits[(int(e[1]), e[2])] = dict(band=e[0], expnum=int(e[1]), ccd=e[2], exptime=float(e[3]), x=int(e[4]), y=int(e[5]), mjd=T, prop=e[7], ra_pred=float(np.interp(T, mjd, ra[:, 0])), dec_pred=float(np.interp(T, mjd, dec[:, 0])),
                                                               ra99=float(np.percentile(np.abs((ra[i, 1:] - ra[i, 0]) * np.cos(np.radians(dec[i, 0])) * 3600), 99)), dec99=float(np.percentile(np.abs(dec[i, 1:] - dec[i, 0]) * 3600, 99)), delta=float(dist[i, 0]), r=float(rh[i, 0]))
        if done % 25 == 0:
            print(done, 'of', len(idx), 'failed', fail, 'exposures found', len(hits), flush=True); json.dump(sorted(hits.values(), key=lambda h: h['mjd']), open('pathscan.json', 'w'), indent=1)
json.dump(sorted(hits.values(), key=lambda h: h['mjd']), open('pathscan.json', 'w'), indent=1)
print('finished; failed queries', fail, 'exposures', len(hits))
for h in sorted(hits.values(), key=lambda h: h['mjd']): print(h['mjd'], h['band'], h['expnum'], h['ccd'], h['exptime'], 'xy', h['x'], h['y'], h['prop'], '99% arcsec', round(h['ra99']), round(h['dec99']))
