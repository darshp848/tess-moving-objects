"""Test of orbit.py on known distant objects: places from JPL Horizons at the times and stations of our images, 0.05 arcsec noise-free; fit from a poor start; compare."""
import sys, csv, requests, numpy as np; sys.path.insert(0, sys.path[0]); from orbit import *
def hz(cmd, stn, utc):
    j = Time(utc, scale='utc').jd; out = {}
    for s in sorted(set(stn)):
        t = [x for x, q in zip(j, stn) if q == s]; p = dict(format='json', COMMAND=f"'{cmd}'", CENTER=f"'{s}@399'", EPHEM_TYPE="'OBSERVER'", QUANTITIES="'1,9,20'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'", TLIST="'" + ' '.join(f'{x:.9f}' for x in t) + "'", TIME_TYPE="'UT'", OBJ_DATA="'NO'")
        r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p, timeout=60).json()['result']; L = r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')
        for x, l in zip(sorted(t), L): q = l.split(','); out[s, x] = (float(q[3]), float(q[4]), float(q[7] if len(q) > 8 else 'nan'))
    return np.array([out[s, x] for s, x in zip(stn, j)])
def vec(cmd, ep):
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='json', COMMAND=f"'{cmd}'", CENTER="'500@0'", EPHEM_TYPE="'VECTORS'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_TABLE="'2'", CSV_FORMAT="'YES'", TLIST=f"'{ep}'", TIME_TYPE="'TDB'", OBJ_DATA="'NO'"), timeout=60).json()['result']; return np.array([float(v) for v in r.split('$$SOE')[1].split('$$EOE')[0].split(',')[2:8]])
if __name__ == '__main__':
    for obj, cmd in (('A2', 'DES=2003 CO1;'), ('A13', 'DES=2002 MS4;'), ('A14', '10199;')):
        R = list(csv.DictReader(open(f'mpc/inputs/{obj}_exposures.csv'))); utc = [r['approx_utc'] for r in R]; stn = [r['stn'] for r in R]; ep = 2458000.5
        H = hz(cmd, stn, utc); x0 = vec(cmd, ep); jd, O = observer([u.replace(' ', 'T') + ':00' for u in utc], stn); S = sky(x0, ep, jd, O)[0]; d = diff(H[:, 0], H[:, 1], S[:, 0], S[:, 1])
        x, C, r, c = fit(x0 + np.r_[np.array([.05, -.04, .03]), np.array([3, -2, 2]) * 1e-5], ep, jd, O, H[:, 0], H[:, 1], np.full((len(R), 2), .05)); e = elements(x, ep); f = elements(x0, ep)
        print(obj, cmd, 'JPL state moved by orbit.py minus Horizons places, largest', abs(d).max().round(4), 'arcsec; refit from a wrong start: largest residual', abs(r).max().round(4), 'a', round(e['a'], 4), 'JPL', round(f['a'], 4), 'q', round(e['q'], 4), round(f['q'], 4), 'distance now', round(S[-1, 2], 1), flush=True)
