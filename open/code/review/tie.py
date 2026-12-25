"""Reviewer test 3: orbit through the ground places ALONE (no TESS term), then where it puts the object for TESS at the nine track times.
tie.py NO OBS.json [prior]   prints offset at mid-sector (arcsec), speed difference (arcsec/day), with the spread of the ground-only orbit."""
import sys, json, numpy as np, cloud, orbfit
from search import orbit, known
no, obsf = sys.argv[1:3]; prior = float(sys.argv[3]) if len(sys.argv) > 3 else 2.
obs = [tuple(o[:5]) for o in json.load(open(obsf))]; C = cloud.Cloud(no, n=3000, span=80)
f0 = orbfit.fit(C, obs)                                  # joint, as the session did
f = orbfit.fit(C, obs, f0['p'], tess=0, prior=prior, it=40)   # ground alone, started at the joint orbit
g = C.m; O = known.tess(C.o['sector']); ts = g.t0 + g.dt; tr = C.o['track']
P = orbfit.draws(f, 600); S = orbit.pack(C.fr, P, np.zeros(len(P))); jd = [cloud.tdb(o[0]) for o in obs]
Q = orbit.Orbits(S['bary'], S['jd'], min(jd + [2457000 + ts[0]]) - 5, max(jd + [2457000 + ts[-1]]) + 5)
dx = []; 
for a, ra0, de0 in zip(ts, tr['ra'], tr['dec']):
    ra, de = known.unit2sky(Q.seen(a + 2457000, O(a))[0]); c = np.cos(np.radians(de0)); dx.append(np.c_[((ra - ra0 + 180) % 360 - 180) * c * 3600, (de - de0) * 3600])
dx = np.array(dx)                                        # time, draw, 2: ground orbit minus TESS track
B = np.c_[np.ones(9), g.dt]; A = np.linalg.pinv(B); k = np.einsum('ij,jnk->ink', A, dx)   # offset at mid, speed difference
off, sp = k[0], k[1]; tra = np.array(tr['ra']); tde = np.array(tr['dec']); c = np.cos(np.radians(tde[4]))
vt = A[1] @ np.c_[(tra - tra[4]) * c * 3600, (tde - tde[4]) * 3600]    # TESS track speed, arcsec/day
print(no, 'joint chi2 %.1f (ground %.1f, tess %.1f) p %.3f' % (f0['chi'], f0['chi_ground'], f0['chi_tess'], f0['prob']), f0['el'])
print('  ground alone chi2 %.2f' % f['chi'], f['el'], 'bound', round(f['bound'], 3), 'draws', len(P))
print('  TESS track speed %.1f %.1f arcsec/day (E, N), %.1f total' % (vt[0], vt[1], np.hypot(*vt)))
print('  best ground-alone orbit minus TESS at mid-sector: %.1f E %.1f N arcsec; speed %.2f E %.2f N arcsec/day' % (off[0, 0], off[0, 1], sp[0, 0], sp[0, 1]))
print('  spread of ground-alone orbits there (1 sigma): place %.1f %.1f arcsec, speed %.2f %.2f arcsec/day' % (*off.std(0), *sp.std(0)))
print('  median of draws: place %.1f %.1f, speed %.2f %.2f' % (*np.median(off, 0), *np.median(sp, 0)))
# in units of the TESS error written in cloud.py: 4 arcsec place (12/sqrt 9), 0.46 arcsec/day speed, plus ground spread
sig = C.sig; sp_sig = sig / np.sqrt((g.dt**2).sum()); pl_sig = sig / 3
zp = off[0] / np.hypot(pl_sig, off.std(0)); zs = sp[0] / np.hypot(sp_sig, sp.std(0))
print('  TESS error used: place %.1f arcsec, speed %.2f arcsec/day; in sigma (with ground spread): place %.1f %.1f, speed %.1f %.1f' % (pl_sig, sp_sig, *zp, *zs))
json.dump(dict(no=no, off=off[0].tolist(), sp=sp[0].tolist(), off_sd=off.std(0).tolist(), sp_sd=sp.std(0).tolist(), vt=vt.tolist(), el=f['el'], chi=f['chi']), open(sys.argv[2].rsplit('/', 1)[-1].replace('.json', '') + '_tie.json', 'w'))
