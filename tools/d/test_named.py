"""Named objects from published positions, objects announced since November 2026, and a SkyBoT comparison."""
import sys, json, numpy as np
from astropy.time import Time
from known import *
K = Known(sys.argv[1]); z = K.z; b = lambda s: Time(s, scale='utc').tt.jd-2457000
def show(t, d):
    r = K.check(d); print(t, '| rate', r['rate_px'], 'pa', r['pa'], '|', [(o['cls'], o['name'], o['V'], o.get('sep_px', o.get('off_px'))) for o in r['objects'] if o['cls'] != 'CROSS'], '| ITF', len(r['itf'] or [])); return r
show('TESS TNO-5, Sector 19', dict(btjd=[b('2019-12-04 12:43'), b('2019-12-17 13:18')], ra=[90.08452, 89.59235], dec=[47.22917, 47.25409]))
show('TESS TNO-5, Sector 60', dict(btjd=[b('2022-12-29 23:18'), b('2023-01-14 09:21')], ra=[99.37295, 98.79628], dec=[45.84628, 45.82309]))
for n, t, ra, dec in [('P9c0002 S20', 1855.712, 127.0033, 47.4983), ('P9c0002 S47', 2593.404, 131.9366, 45.5372), ('DTN0002 2019', b('2019-01-24'), 123.1377, -15.8290), ('DTN0002 2021', b('2021-01-22'), 128.6649, -17.6278), ('DTN0001 2019', b('2019-02-19'), 218.9952, -58.0731)]:
    B, lim, H, rec = K.supp; k = n.split()[0]; c = [i for i, r in enumerate(rec) if r['name'] == k]
    K.loose = (99., 360.); hit = {(o['name'], o['off_px'], o['rate'], o['pa'], o['r'], o['V']) for o in K.weak(Track(dict(btjd=t, ra=ra, dec=dec, rate_px=4., pa=270.)), vec(ra, dec), set()) if o['cls'] == 'REPORTED' and o['name'] == k}; K.loose = (1., 8.)
    print(n, 'in list', len(c), 'found (off_px, rate, pa, r, V):', hit)
# newest designations: 2026 V, W, X, Y and any with a reference from November on; must be in the file with a finite state
new = np.array([str(n)[:6] in ('2026 V', '2026 W', '2026 X', '2026 Y') for n in z['name']])
ref = np.array([str(r)[:7] in ('E2026-V', 'E2026-W', 'E2026-X', 'E2026-Y') for r in z['ref']])
print('designated in 2026 V-Y:', new.sum(), '; orbit reference MPEC 2026-V to Y:', ref.sum(), '; of those with a > 5.5:', (ref & (z['a'] > 5.5)).sum())
for n in ['2026 ED138', '2010 WD81', '2026 XZ5', '2025 LK15', '2026 XE3', '2026 WM7', '2026 XB1', '2026 XP12', '2026 WR3', '2026 WW3', '2026 WY9', '2026 VC19', '2026 VF8']: print(n, 'present' if n in z['name'] else 'ABSENT', end='; ')
for n in ['X4', 'X6']: print('A/2026', n, [str(x) for x in z['name'] if 'A/2026 '+n in x], end='; ')
print()
