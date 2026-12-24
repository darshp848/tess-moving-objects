"""Compare orbits with every distant object of the MPC file on the date of that object's own last observation, when even a 7-day
orbit gives the right place. This finds identifications that a prediction to the TESS date misses (2026 GW20 was 16 deg off).
lastobs.py DATADIR states.json   states.json: {name: {"epoch": JD TDB, "state": barycentric ICRF, au and au/day}}"""
import sys, json, gzip; import numpy as np
from known import *; from kernels import kick, drift, _drift_all, elements_to_state
from astropy.time import Time
import functools
@functools.lru_cache(None)
def epoch(s):
    D = '0123456789ABCDEFGHIJKLMNOPQRSTUV'; return Time(f"{ {'I': 18, 'J': 19, 'K': 20}[s[0]]}{s[1:3]}-{D.index(s[3]):02}-{D.index(s[4]):02}", scale='tt').jd
utc = functools.lru_cache(None)(lambda s: Time(s, scale='utc').jd)
AU = 149597870.7; K = Known(sys.argv[1]); P = K.spk; sun = lambda j: P[0, 10].compute(j)/AU
gm = K2/np.array([6023682.156, 408523.7187, 328900.56, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
R = []
with gzip.open(K.D/'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
    for l in f:
        if l.startswith('-----'): break
    for l in f:
        try:
            M, w, O, i, e, a = [float(l[p:q]) for p, q in ((26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]; d = l[194:202]
            if a*(1+e) < 5 or a < 4.5 or a*(1-e) < 1.5: continue
            R.append((l[166:194].strip() or l[:7], l[105], l[8:13], l[123:136].strip(), a, e, i, O, w, M, epoch(l[20:25]), utc(f'{d[:4]}-{d[4:6]}-{d[6:]}')))
        except (ValueError, KeyError): pass
a, e, i, O, w, M, ep, t = np.array([r[4:] for r in R], float).T; print(len(R), 'orbits with a over 4.5 au and aphelion beyond 5 au')
M = (np.radians(M)+np.pi)%(2*np.pi)-np.pi
Y = elements_to_state(a*(1-e), e, np.radians(i), np.radians(O), np.radians(w), M/np.sqrt(K2)*a**1.5); _drift_all(Y, t-ep)
j0, inv = np.unique(np.round(t-.5)+.5, return_inverse=True)       # one day grid, objects moved to it
_drift_all(Y, j0[inv]-t); E = np.array([(P[0, 3].compute(j)+P[3, 399].compute(j))/AU-sun(j) for j in j0])[inv]
def unit(v): return v/np.linalg.norm(v, axis=1, keepdims=True)
def geo(Y, dt):      # geocentric direction with light time, Earth fixed at the date
    Z = Y.copy(); tau = np.linalg.norm(Z[:, :3]-E, axis=1)/173.1446; _drift_all(Z, -tau); return Z[:, :3]-E, Z
G, _ = geo(Y, 0); keep = t > 2451545-3650
res = {}
for name, S in json.load(open(sys.argv[2])).items():
    st = np.array(S['state'], float); e0 = S['epoch']; st[:3] -= sun(e0); st[3:] -= (sun(e0+.05)-sun(e0-.05))/.1
    Q = np.zeros((len(j0), 6))
    for idx in (np.flatnonzero(j0 >= e0), np.flatnonzero(j0 < e0)[::-1]):
        y = st.copy(); T = e0
        for k in idx:
            n = max(1, int(np.ceil(abs(j0[k]-T)/8))); h = (j0[k]-T)/n
            for _ in range(n):
                m = T+h/2; drift(y, h/2); kick(y, np.stack([P[0, q].compute(m)/AU for q in range(1, 9)])-sun(m), gm, h); drift(y, h/2); T += h
            Q[k] = y
    A, Z = geo(Q[inv], 0); sep = np.degrees(np.arccos(np.clip((unit(A)*unit(G)).sum(1), -1, 1))); sep[~keep] = 999; o = np.argsort(sep)[:4]
    print(name); res[name] = []
    for k in o: 
        q = dict(object=R[k][0], U=R[k][1], H=R[k][2], arc=R[k][3], sep_deg=round(float(sep[k]), 3), r_catalog=round(float(np.linalg.norm(Y[k, :3])), 1), r_ours=round(float(np.linalg.norm(Q[inv[k], :3])), 1), i=float(i[k]), node=float(O[k]), last=float(t[k])); res[name].append(q); print('   ', q)
json.dump(res, open(sys.argv[2].replace('.json', '_lastobs.json'), 'w'), indent=1)
