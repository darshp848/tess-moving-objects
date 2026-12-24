"""extend.py PEAK [obs.json] : go through every NSC DR2 exposure night near the place (single detections grouped by time) and list those inside the
95% ellipse of the fitted orbit (or of the TESS-only cloud when no obs.json is given)."""
import sys, json, glob, pickle, numpy as np, cloud as c, link_ground as l, follow_pair as F
from collections import defaultdict
from known_place import get
from search import known
k = sys.argv[1]; days = float(sys.argv[3]) if len(sys.argv) > 3 else 120.; M = {}
for f in glob.glob(l.D + f'obj_{k}_*.pkl'):
    for x in pickle.load(open(f, 'rb')): M[x['id']] = x
G = defaultdict(list)
for x in M.values():
    if x['ndet'] == '1': G[round(float(x['mjd']), 4)].append(x)
S0, im = pickle.load(open(l.D + k + '.pkl', 'rb')); mid = S0['t0'] + 56999.5; T = sorted(t for t in G if abs(t - mid) < days and len(G[t]) > 2)
if len(sys.argv) > 2 and sys.argv[2] != '-': o = get(k, json.load(open(sys.argv[2]))); P, _ = F.places(k, o[3], o[0], o[4], [t + 45 / 86400 for t in T])
else: P = c.places(S0, [t + 45 / 86400 + 2400000.5 + 69.184 / 86400 for t in T], l.site)
for t, (ra, de) in zip(T, P):
    a0, d0 = np.median(ra), np.median(de); cd = np.cos(np.radians(d0)); V = np.cov(np.array([(ra - a0) * cd, de - d0]) * 3600) + .15 * np.eye(2); iv = np.linalg.inv(V); w = np.sqrt(np.linalg.eigvalsh(V)); r = np.array([((float(x['ra']) - a0) * cd * 3600, (float(x['dec']) - d0) * 3600) for x in G[t]]); q = np.einsum('ni,ij,nj->n', r, iv, r)
    print('%.4f (%+.0f d) singles %d, place %.5f %.5f axes %.1f x %.1f, nearest single %.0f arcsec' % (t, t - mid, len(r), a0, d0, w[1], w[0], np.hypot(*r.T).min()))
    for j in np.argsort(q):
        if q[j] > 9.2: break
        x = G[t][j]; b = next((b for b in ('g', 'r', 'i', 'z', 'vr') if float(x[b + 'mag']) < 90), None)
        if b and float(x[b + 'err']) < .217: print('      chi2 %.1f off %.1f %.1f %s %.2f +- %.2f fwhm %.2f cs %.2f  %s %s' % (q[j], *r[j], b, float(x[b + 'mag']), float(x[b + 'err']), float(x['fwhm']), float(x['class_star']), x['ra'][:11], x['dec'][:11]))
