# raw search path against JPL positions as seen from TESS
from orb import *; import archives as A
K = json.load(open('/home/user/tess-moving-objects/results/part-c/s0003_1_3_known.json'))['fwd']
PK = json.load(open('/home/user/work/lead/data/small/s0003_1_3/peaks_fast_fwd.json'))
for i, name in ((0, 'DES=C/2012 F3;CAP'), (1, '670321')):
    k = K[i]; T = k['track']; h = min((h for t in PK.values() for h in t['hits']), key=lambda h: np.hypot(h['x'] - k['x'], h['y'] - k['y']))
    print(name, 'delta', h['delta'], 'va,vb', h['va'], h['vb'], 'z', h['z'], 'xy', h['x'], h['y'], 'v', h['vx'], h['vy'], 'seg', h['seg'])
    b = np.array(T['btjd']) + 2457000
    try:
        # JPL wants TDB->UT; 69.2 s
        L = link.unit(np.array(T['ra']), np.array(T['dec'])); ts = b - (ephem.tess(b) * L).sum(1) / link.C
        j = A.jpl_radec(name, ts - 69.184 / 86400 - 2400000.5, '500@-95')
        q = np.stack([(np.array(T['ra']) - j[:, 0]) * np.cos(np.radians(j[:, 1])), np.array(T['dec']) - j[:, 1]], 1) * 3600; print(q.round(1).tolist())
    except Exception as e: print(str(e)[-600:])
