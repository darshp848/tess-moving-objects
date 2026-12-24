"""Session G: along the orbit of one of our objects, which MPC distant-object orbits lie within RADIUS deg on a set of dates (two-body from their epoch)?
known_path.py FIT.json Distant.txt RADIUS MJD,MJD,...   Short-arc orbits are only good near their own observations, so the dates should include 2025 and 2026."""
import sys, json, math, numpy as np
sys.path.insert(0, '../code_F'); import nb, near_known as K
F = json.load(open(sys.argv[1])); y = np.array(F['state']); ep = F['epoch_mjd_tdb']; R = K.load(sys.argv[2]); rad = float(sys.argv[3]); T = np.array([float(x) for x in sys.argv[4].split(',')])
f = nb.integrate(y[:3], y[3:], ep, np.r_[T, ep], rtol=1e-10); a, d, D = nb.observe(f, T, nb.earth(T))
for t, ra, de, dl in zip(T, a, d, D):
    P = K.place(R, t); sep = np.hypot(((P[:, 0] - ra + 180) % 360 - 180) * math.cos(math.radians(de)), P[:, 1] - de); j = np.argsort(sep); n = int((sep < rad).sum())
    print('MJD %.1f our place RA %.4f Dec %.4f delta %.2f au; %d of %d orbits within %.1f deg' % (t, ra, de, dl, n, len(R), rad))
    for k in j[:max(n, 2)]: r = R[k]; print('    %.3f deg  %-26s r %.1f a %.1f e %.2f i %.1f U %s nobs %s arc %s H %s' % (sep[k], r['name'], P[k, 2], r['a'], r['e'], r['i'], r['U'], r['nobs'], r['arc'], r['H']))
