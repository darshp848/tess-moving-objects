"""TESS places. A11: the blind Sector 18 track (branch survey-e), two ends. A14: the places of the orbit from the two blind TESS peaks alone
(n1_orbit0.json, Sectors 20 and 47), five geocentric places in each sector. 10 arcsec per axis and sector place is honest: half a pixel."""
import json, numpy as np, urllib.parse, urllib.request
from data import git, S
def spacecraft(jd):
    u = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(dict(format='text', COMMAND="'-95'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST=' '.join("'%.6f'" % j for j in jd), TLIST_TYPE="'JD'", OUT_UNITS="'AU-D'", REF_PLANE="'FRAME'", CSV_FORMAT="'YES'", VEC_TABLE="'1'"), quote_via=urllib.parse.quote)
    v = urllib.request.urlopen(u, timeout=60).read().decode(); return np.array([[float(c) for c in l.split(',')[2:5]] for l in v.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
def places(o):
    """list of (jd_tdb, ra, dec, observer xyz)"""
    if o == 'A11':
        t = json.loads(git('survey-e:results/part-c/s0018_1_3_slow_known.json'))['fwd'][1]['track']; k = [0, -1]; jd = np.array(t['btjd'])[k] + 2457000; return [(a, b, c, x) for a, b, c, x in zip(jd, np.array(t['ra'])[k], np.array(t['dec'])[k], spacecraft(jd))]
    q = json.loads(git('lead:results/followup/n1_orbit0.json')); s = S.Obj.__new__(S.Obj); ep = q['epoch_jd_tdb']; x = np.array(q['bary_icrf_state_au_auday']); k0 = int(np.argmin(abs(S.PT - ep))); out = []
    # the state is moved to the nearest grid date by a straight Kepler-free step of under 2 days, then integrated
    dt = S.PT[k0] - ep; a = np.empty(3); S._acc(x[:3], k0, S.PP, S.MASS, a); p, v = x[:3] + x[3:] * dt + a * dt * dt / 2, x[3:] + a * dt
    for c in (2458855., 2459593.):
        for d in (-11, 11):
            j = c + d; ob = S.earth(np.array([j]))[0]; r = 14.
            for _ in range(5): D = S.propagate(p, v, k0, np.array([j - r / S.C]), S.PT, S.PP, S.MASS)[0, :3] - ob; r = np.linalg.norm(D)
            out.append((j, np.degrees(np.arctan2(D[1], D[0])) % 360, np.degrees(np.arcsin(D[2] / r)), ob))
    return out
if __name__ == '__main__':
    R = {o: [[a, b, c, list(map(float, x))] for a, b, c, x in places(o)] for o in ('A14', 'A11')}; json.dump(R, open('link/work/tess.json', 'w'), indent=1); print(R)
