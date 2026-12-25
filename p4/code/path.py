"""Path of each object every 2 days, 1996 to 2026, with error ellipse and expected magnitude change.  path.py ORBITS.json -> S/q/path.npz
dmag = 5 log(r delta) + 0.05 mag/deg x phase, zero point from the measured r-like magnitudes."""
import sys, os, json, numpy as np, core, ours
S = os.environ['S']; COL = dict(g=.6, r=0., i=-.15, z=-.2, Y=-.2, VR=0., u=2.)
def phase(r, d, R): return np.degrees(np.arccos(np.clip((r * r + d * d - R * R) / (2 * r * d), -1, 1)))
def geom(o, jd, stn=None):
    q = ours.place(o, jd, stn); R = np.linalg.norm(core.earth(core.utc2tdb(np.atleast_1d(jd))) - np.array([core.P[int(round(x - core.TG)), 0] for x in np.atleast_1d(jd)]), axis=1)
    for a, b in zip(q, R): a['dm'] = float(5 * np.log10(a['r'] * a['delta']) + .05 * phase(a['r'], a['delta'], b))
    return q
def H0(name, o, J):
    P = J[name]['positions']; g = geom(o, [ours.iso(p['utc_mid']) for p in P], 'W84'); v = [p['mag'] - COL[p['band']] - q['dm'] for p, q in zip(P, g)]; return float(np.median(v)), float(np.std(v))
if __name__ == '__main__':
    O = json.load(open(sys.argv[1])); J = json.load(open(os.path.dirname(ours.HERE) + '/positions.json')); jd = np.arange(2450100.5, 2461390, 2.); out = dict(jd=jd)
    for k in ('A33', 'A34', 'A35'):
        h, s = H0(k, O[k], J); q = geom(O[k], jd); out[k] = np.array([[a['ra'], a['dec'], a['long'], a['short'], a['pa'], a['r'], a['delta'], h + a['dm']] for a in q]); print(k, 'H_r %.2f scatter %.2f' % (h, s))
        for y in range(1998, 2027): m = out[k][(jd > 2451545 + (y - 2000) * 365.25) & (jd < 2451545 + (y - 1999) * 365.25)]; i = m[:, 7].argmin(); print('  ', y, 'brightest r %.2f' % m[i, 7], 'at %.2f %.2f' % (m[i, 0], m[i, 1]), '1sig %.1f x %.2f' % (m[i, 2], m[i, 3]))
    np.savez(S + '/q/path.npz', **out)
