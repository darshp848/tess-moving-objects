"""Where do my orbits of the three S13 objects fall in the sectors of Han et al.'s TNO-9, Candidate-1, Candidate-3? Uses the repository's field headers (search/known.field, sky2pix) only for the TESS pointing."""
import os, sys, json, numpy as np; os.environ['TESS_KNOWN_CACHE'] = '/root/work/rev/kc'; sys.path.insert(0, '/root/work/rev'); sys.path.insert(0, '/home/user/tess-moving-objects'); import orb
from search import known
_sd = {}
def sector_days():
    for q in (13, 67, 94, 95, 105):
        if q not in _sd:
            f = '/root/work/rev/kc/days_%d.json' % q
            if not os.path.exists(f): json.dump([d for y in known.ls(f'tess/public/ffi/s{q:04}/', '/') for d in known.ls(y, '/')], open(f, 'w'))
            _sd[q] = json.load(open(f))
    return _sd
known.sector_days = sector_days
T = {k: orb.Traj(np.array(json.load(open(f'/root/work/rev/fit13_{k}.json'))[k]['Xj']), 2458668.5, 2458600., 2461300.) for k in ('p1', 'p2', 'p3')}
for s, cam, ccd in [(67, 1, 3), (67, 1, 2), (94, 1, 3), (94, 1, 2), (95, 1, 1), (105, 1, 3), (105, 1, 2)]:
    try: f = known.field(s, cam, ccd)
    except Exception as e: print(s, cam, ccd, 'no header:', str(e)[:100], flush=True); continue
    w = known.trimmed_wcs(__import__('astropy.io.fits', fromlist=['Header']).Header(f['header'])) if not hasattr(known, 'wcs_of') else known.wcs_of(f)
    jd = (f['t0'] + f['t1']) / 2 + 2457000.; E = orb.earth(np.array([jd])).T; sun = orb.body(10, jd)
    for k in T:
        ra, de, r = T[k].sky(np.array([jd]), E); x, y = known.sky2pix(w, ra[:, 0], de[:, 0]); hr = np.linalg.norm(T[k].pos(np.array([jd]))[0, 0] - sun)
        on = np.isfinite(x[0]) and 0 <= x[0] < 2048 and 0 <= y[0] < 2048
        print(f'S{s} {cam}-{ccd} mid JD {jd:.1f}', k, 'RA %.3f Dec %.3f' % (ra[0, 0], de[0, 0]), 'x %.0f y %.0f' % (x[0], y[0]), 'ON CCD' if on else 'off', 'r_helio %.2f' % hr, flush=True)
