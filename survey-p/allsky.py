"""Same overlap table for every sector (1 to 111): CCDs whose centre lies within 30 deg of the ecliptic.
python survey-p/allsky.py FIRST LAST  -> survey-p/allsky_FIRST_LAST.csv.  Only pointing, star density, elongation, overlap; no pixels."""
import sys, json, csv, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); P = ROOT / 'survey-p'
from search.known import field, wcs_of, sky2pix, sector_days, mids
from search.fields import gaia, earth
from astropy.coordinates import SkyCoord
from astropy_healpix import HEALPix
hp = HEALPix(32, 'nested', frame='icrs'); dens = gaia(); a, b = map(int, sys.argv[1:3]); have = [s for s in sector_days() if a <= s <= b]
dk = [tuple(map(int, k.split('_'))) for k in json.load(open(P / 'done_fields.json'))]
def W(j):
    try: return wcs_of(field(*j))
    except Exception as e: print('no header', j, repr(e)[:80]); return None
lat = lambda w: SkyCoord(*w.all_pix2world(1023.5, 1023.5, 0), unit='deg').barycentricmeanecliptic
with ThreadPoolExecutor(4) as p:
    one = [(s, c, 1) for s in have for c in range(1, 5)]; w1 = dict(zip(one, p.map(W, one))); cams = [(j[0], j[1]) for j, w in w1.items() if w is not None and abs(lat(w).lat.deg) < 38]
    rest = [(s, c, k) for s, c in cams for k in (2, 3, 4)]; w1.update(zip(rest, p.map(W, rest))); D = dict(zip(dk, p.map(W, dk)))
g = np.linspace(20, 2027, 24); gx, gy = [q.ravel() for q in np.meshgrid(g, g)]; cen = {k: SkyCoord(*w.all_pix2world(1023.5, 1023.5, 0), unit='deg').cartesian.xyz.value for k, w in D.items()}; rows = []
for j, w in sorted(w1.items()):
    if w is None: continue
    e = lat(w)
    if abs(e.lat.deg) > 30: continue
    sky = w.all_pix2world(gx, gy, 0); G = SkyCoord(*sky, unit='deg'); C = SkyCoord(*w.all_pix2world(1023.5, 1023.5, 0), unit='deg'); n = C.cartesian.xyz.value; m = np.zeros(len(gx), bool); R = earth(mids()[j[0]])[0]
    for k in dk:
        if cen[k] @ n > np.cos(np.deg2rad(18)): x, y = sky2pix(D[k], *sky); m |= (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
    rows.append(dict(sector=j[0], cam=j[1], ccd=j[2], ra=round(C.ra.deg, 2), dec=round(C.dec.deg, 2), ecl_lon=round(e.lon.deg, 1), ecl_lat=round(e.lat.deg, 1), gal_lat=round(C.galactic.b.deg, 1), elong=round(float(np.rad2deg(np.arccos(n @ -R / np.linalg.norm(R)))), 1), stars=int(dens[hp.skycoord_to_healpix(G)].mean()), searched=round(float(m.mean()), 2)))
with open(P / f'allsky_{a}_{b}.csv', 'w', newline='') as h: q = csv.DictWriter(h, rows[0].keys()); q.writeheader(); q.writerows(rows)
print(len(rows), 'CCDs')
for r in rows:
    if r['searched'] < .3 and abs(r['gal_lat']) >= 15: print(*r.values())
