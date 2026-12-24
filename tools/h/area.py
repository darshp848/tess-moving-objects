"""Sky area of worker H's finished CCD-sectors, once each and without overlaps (healpix, nside 256).  cd WORKTREE; python REPO/tools/h/area.py REPO"""
import sys, json, re, numpy as np; sys.path.insert(0, '.')
from pathlib import Path
from astropy_healpix import HEALPix
from astropy.coordinates import SkyCoord
import astropy.units as u
from search import load
R = Path(sys.argv[1]); hp = HEALPix(256, 'ring'); A = hp.pixel_area.to_value(u.deg ** 2); S = []; g = np.arange(4, 2048, 8.); x, y = map(np.ravel, np.meshgrid(g, g)); tot = 0; ov = []
for l in (R / 'CLAIMS-H.csv').read_text().splitlines()[1:]:
    k = tuple(map(int, l.split(',')[:3])); m = Path('data/small') / 's{:04}_{}_{}'.format(*k) / 'meta.json'
    if not m.exists(): continue
    r, d = load.get_wcs(json.load(open(m))).all_pix2world(x, y, 0); p = set(hp.lonlat_to_healpix(r * u.deg, d * u.deg).tolist()); a = len(p) * A; tot += a
    for q, P in S:
        if len(p & P) > .05 * len(p): ov.append((q, k, round(len(p & P) / len(p), 2)))
    S.append((k, p)); print(k, f'{a:.0f} sq deg')
print('sum', round(tot), 'without overlaps', round(len(set().union(*[p for _, p in S])) * A), 'overlaps', ov)
