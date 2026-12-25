"""Reviewer: extra fits. Usage: python review_extra.py DE440S.bsp
A33 without the weak image of 2019-01-26 03:56; A34 with the September 2018 clock moved; A33 with the 2017 clock moved."""
import sys, json, os, copy, numpy as np
bsp = sys.argv[1]; sys.argv = [sys.argv[0], bsp]
import orbit2 as O
from astropy.time import Time, TimeDelta
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(HERE + '/../positions.json')); OB = json.load(open(HERE + '/../orbits.json'))['objects']
out = {}
def run(lab, o, pos):
    f = O.fit(pos, np.array(OB[o]['barycentric_state_icrf']), OB[o]['epoch_jd_tdb'])
    out[lab] = dict(n=len(pos), chi2=round(f['chi2'], 2), dof=f['dof'], p=round(f['p'], 4), max_abs_z=round(float(max(abs(f['z_ra']).max(), abs(f['z_dec']).max())), 2)); print(lab, out[lab], flush=True)
def shift(pos, year, dt):
    q = copy.deepcopy(pos)
    for p in q:
        if p['utc_mid'].startswith(year): p['utc_mid'] = (Time(p['utc_mid'].rstrip('Z')) + TimeDelta(dt, format='sec')).isot
    return q
a33 = P['A33']['positions']
run('A33 without c4d_190126_035548', 'A33', [p for p in a33 if p['image'] != 'c4d_190126_035548'])
run('A33 without c4d_190126_035548 and without 2017', 'A33', [p for p in a33 if p['image'] != 'c4d_190126_035548' and not p['utc_mid'].startswith('2017')])
for dt in (-60, -30, 30, 60): run('A34, September 2018 times %+d s' % dt, 'A34', shift(P['A34']['positions'], '2018', dt))
for dt in (-75, 75): run('A33, 2017 time %+d s' % dt, 'A33', shift(a33, '2017', dt))
json.dump(out, open(HERE + '/review_extra.json', 'w'), indent=1)
