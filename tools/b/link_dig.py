#!/usr/bin/env python3
"""DECam search (Legacy Surveys DR10) for an object linked between two TESS sectors, with the lead's rule.
link_dig.py TRACKS.json OUT.json C_TOOLS_DIR [SPAN_DAYS]     TRACKS: list of tracks for worker C's link.py
Orbits are drawn from the covariance of the link fit, widened by 1.5. Images and the pass rule: search/followup.py, legacy_list and dig."""
import sys, os, json, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R, sys.argv[3], os.path.join(R, 'tools', 'b')]
import link, ephem
from pathlib import Path
from astropy.time import Time
from search import followup as fu, orbit, known
T = json.load(open(sys.argv[1])); f = link.fit(T); D = link.Data(sorted(T, key=lambda q: q['line']['start'])); p, c, cov = link.lm(D, np.array(f['par'])); rng = np.random.default_rng(0)
P = p + 1.5 * rng.multivariate_normal(np.zeros(6), cov, 700, method='eigh'); el = [link.elements(D, q) for q in P]; P = P[[e['e'] < 1 and 0 < e['r'] < 200 for e in el]][:400]; print('link', link.verdict(f), {k: round(v, 3) for k, v in f.items() if isinstance(v, float)}, len(P), 'orbits', flush=True)
import time; _at = fu.legacy_at
def slow_at(ra, de, layer='ls-dr10'):       # the viewer drops requests when busy: ask again, with pauses
    for k in range(6):
        try: return _at(ra, de, layer)
        except Exception as e: time.sleep(3 + 6 * k); err = e
    raise err
fu.legacy_at = slow_at
class Cloud:
    T0 = D.t0
    def at(s, mjd, site=None):
        t = Time(mjd, format='mjd', scale='utc'); jd = t.tdb.jd; ob = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
        if site: a = fu.SITE[site]; ob = ob + fu.EarthLocation.from_geodetic(a[0] * fu.u.deg, a[1] * fu.u.deg, a[2] * fu.u.m).get_gcrs_posvel(t)[0].xyz.to_value(fu.u.au)
        o = np.array([link.model(q, D.F, D.o0, D.t0, np.array([jd]), ob[None], link.PT[0], link.PP, link.MASS)[0] for q in P]); return (o / np.linalg.norm(o, axis=1)[:, None]).T
    middle = fu.Cloud.middle
C = Cloud(); m0 = C.T0 - 2400000.5; print('region (RA, Dec, length and width in arcmin) by year', {k: [round(v, 4) for v in C.middle(m0 + k)] for k in (-1400, -700, -300, 0, 400, 750, 1000, 1400)}, flush=True)
rows, bad, days = fu.legacy_list(C, span=float(sys.argv[4]) if len(sys.argv) > 4 else 1500, log=print); print(len(rows), 'exposures', [(r['image'], round(r['day'])) for r in rows], 'no answer', len(bad), flush=True)
json.dump(dict(link=f, rows=rows, no_answer=bad), open(sys.argv[2] + '.list', 'w'), default=str)
out = fu.dig(C, rows, Path(sys.argv[2] + '_ccd'), log=print); json.dump(dict(link=f, rows=out), open(sys.argv[2], 'w'), indent=1, default=str)
