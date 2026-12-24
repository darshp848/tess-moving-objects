"""ZTF stacks for an orbit from linked TESS tracks (saved by peak2_orbit.py). python -m methods.ztf_linked ORBIT.pkl NAME MJD_MID [DAYS]"""
import search, json, os, pickle, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'linktool')); sys.path.insert(0, 'tools/b')
from pathlib import Path
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
import link
from search import followup as f, known
W = Path('/home/user/runs/ztf2'); W.mkdir(exist_ok=True)


class Cloud:
    """Same interface as followup.Cloud: unit vectors of all drawn orbits, seen from Palomar."""
    def __init__(self, fn, mid): o = pickle.load(open(fn, 'rb')); self.o = o; self.T0 = mid + 2400000.5
    def at(self, mjd, site=None):
        t = Time(mjd, format='mjd', scale='utc'); jd = t.tdb.jd; ob = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
        if site: s = f.SITE[site]; ob = ob + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
        return np.array([link.model(p, self.o['F'], self.o['o0'], self.o['t0'], np.array([jd]), ob[None], link.PT[0], link.PP, link.MASS)[0] for p in self.o['orbits']]).T
    def middle(self, mjd, site=None): U = self.at(mjd, site); m = np.median(U, 1); ra, de = known.unit2sky(m / np.linalg.norm(m)); return float(ra), float(de), 0., 0.


if __name__ == '__main__':
    fn, name, mid = sys.argv[1], sys.argv[2], float(sys.argv[3]); days = float(sys.argv[4]) if len(sys.argv) > 4 else 32.; C = Cloud(fn, mid); rows, bad = f.ztf_list(C, days); print(name, 'listed', len(rows), 'no answer', bad, 'nights', len({int(r['mjd']) for r in rows}), 'place', [round(v, 5) for v in C.middle(mid, 'ztf')[:2]], flush=True)
    r = f.ztf_stack(C, rows, clip=4., inject=(21.5, 22.)); r['dropped'] = len(r.get('dropped', [])); print(name, json.dumps(r), flush=True); json.dump(r, open(W / f'{name}.json', 'w'))
