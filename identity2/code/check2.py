"""Independent look at a match: check2.py GROUP DESIGNATION. (a) our cloud (two TESS lines only) at their dates: centre, width, their offset in sigma;
(b) places from JPL Horizons (JPL's own orbit, our TESS data not in it) against the TESS places; (c) residuals per sector in the joint fit; (d) brightness."""
import sys, json, numpy as np, core, urllib.parse, urllib.request
from joint import tess, mpcobs, C, TR, MP
g, des = sys.argv[1:3]; d, _ = mpcobs(des); T = tess(g); t0 = float(C[g + '_t0']); i = [0, len(d['t']) // 2, len(d['t']) - 1]; Q = []
for X in C[g][:900]: D = core.look(X, t0, d['t'][i], d['obs'][i], core.P, core.MASS); Q.append(D / np.linalg.norm(D, axis=1)[:, None])
Q = np.array(Q); u = core.unit(d['ra'][i], d['dec'][i])
for k in range(3):
    f = core.frame(u[k]); q = np.stack([Q[:, k] @ f[0], Q[:, k] @ f[1]], 1) * core.AS; c = np.cov(q.T); w, v = np.linalg.eigh(c); m = np.median(q, 0); z = (v.T @ m) / np.sqrt(w); print(f"JD {d['t'][i[k]]:.1f}: their place lies {np.hypot(*m):.0f}\" from the cloud centre; cloud 1 sigma {np.sqrt(w[1]):.0f}\" x {np.sqrt(w[0]):.1f}\"; offset {z[1]:+.1f}, {z[0]:+.1f} sigma")
m = MP['M:' + des]; D = core.look(m[9], m[10], T.t, T.obs, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; e = np.stack([((D - T.u) * T.E).sum(1), ((D - T.u) * T.N).sum(1)], 1) * core.AS; print('MPC orbit alone against the TESS places, arcsec E, N:', e.round(0).tolist())
q = dict(format='json', COMMAND=f"'DES={des};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'", TLIST="'" + ' '.join(f'{t - 69.184 / 86400:.6f}' for t in T.t) + "'", QUANTITIES="'1,9,20,36'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'")
r = json.load(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=60))['result']
if '$$SOE' in r:
    L = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]; D = core.unit(np.array([float(l[3]) for l in L]), np.array([float(l[4]) for l in L])); e = np.stack([((D - T.u) * T.E).sum(1), ((D - T.u) * T.N).sum(1)], 1) * core.AS; print('JPL orbit alone against the TESS places, arcsec E, N:', e.round(0).tolist()); print('JPL row 1 and 10 (V, S-brt, distance, deldot, sigmas):', L[0][5:], L[min(9, len(L) - 1)][5:])
else: print(r[-500:])
for f in ('joint_L.json', 'joint_K.json', 'joint_A12.json'):
    try: J = json.load(open(core.DL.parent / 'work' / f))
    except FileNotFoundError: continue
    for x in J:
        if x['group'] == g and x['name'] == 'M:' + des and 'state' in x: D = core.look(np.array(x['state']), x['epoch'], T.t, T.obs, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; e = np.stack([((D - T.u) * T.E).sum(1), ((D - T.u) * T.N).sum(1)], 1) * core.AS; print('joint orbit minus TESS places, arcsec E, N:', e.round(0).tolist())
for s in TR['groups'][g]: print(s, 'z', TR['tracks'][s]['z'], 'fitted distance', round(TR['tracks'][s]['delta'], 1), 'V', TR['tracks'][s]['V'])
