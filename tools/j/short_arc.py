"""For links A, B, C: carry the TESS orbit to the middle date of every short-arc JPL object with a similar plane and give the distance."""
import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import time, numpy as np, requests, third
from lite import link, ephem
from datetime import date
K = dict(A=([('s0020_1_2', 'fast', 738, 732), ('s0047_1_1', 'fast', 1367, 617)], {'2011 UU412': '2011-11-12', '2026 DL87': '2026-03-20', '2026 DY90': '2026-04-15', '2026 GA29': '2026-05-20', '2026 HW28': '2026-06-01', '2015 HG195': '2026-06-14'}),
 B=([('s0020_1_2', 'slow', 683, 334), ('s0047_1_2', 'slow', 988.6, 846), ('s0060_1_1', 'slow', 1181, 1404)], {'1999 DG8': '1999-02-16', '2025 MO402': '2025-07-28', '2026 EF177': '2026-04-12'}),
 C=([('s0020_1_2', 'slow', 435.5, 352.7), ('s0047_1_2', 'slow', 1208.2, 258.5)], {'2009 JU18': '2009-05-19', '2009 KT36': '2009-05-23', '2015 HC199': '2026-07-10', '2025 VK39': '2025-11-20', '2025 VL47': '2025-11-21', '2026 DP89': '2026-03-20', '2026 DX92': '2026-05-04', '2026 EG135': '2026-04-12', '2026 GH28': '2026-05-12', '2026 GK131': '2026-05-28', '2026 HP21': '2026-05-20', '2026 HX21': '2026-05-20'}))
def jpl(a):
    d, t = a; P = dict(format='json', COMMAND=f"'DES={d};'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@399'", TLIST=f"'{t}'", QUANTITIES="'1,9,20'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'", CAL_FORMAT="'JD'")
    for k in range(4):                                  # one request at a time, longer pause after an error
        time.sleep(.5 + 3 * k)
        try: x = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=P, timeout=20).json()['result']; break
        except Exception: x = ''
    if '$$SOE' not in x: return None
    r = x.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); return float(r[0]), float(r[3]), float(r[4]), r[5].strip()
for n, (L, C) in K.items():
    t = [third.track(*a) for a in L]; q, D, P = third.cloud(t, n=100)
    R = [jpl(c) for c in C.items()]
    for (d, day), r in zip(C.items(), R):
        if r is None: print(n, d, 'no JPL place'); continue
        ts = np.array([r[0]]); U = np.array([link.model(p, D.F, D.o0, D.t0, ts, ephem.earth(ts).reshape(1, 3), link.PT[0], link.PP, link.MASS)[0] for p in P]); m = np.median(U, 0); m /= np.linalg.norm(m); f = link.frame_at(np.degrees(np.arctan2(m[1], m[0])), np.degrees(np.arcsin(m[2]))); s = np.degrees(np.std(link.plane(U, f), 0)).max()
        print(n, d, day, 'V', r[3], 'distance %.2f deg, spread of the TESS orbit %.3f deg' % (np.degrees(np.arccos(np.clip(m @ link.unit(r[1], r[2]), -1, 1))), s), flush=True)
