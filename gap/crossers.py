"""Catalogued objects at 6 to 18 px/day that cross a gap between two chips of camera 1 (known answers).  python -m gap.crossers S0 S1"""
import sys, json, numpy as np
from search import known as K
from search.load import get_wcs
from astropy.io import fits
VM = 21.8


def main(s0, s1):
    o = K.load_orbits(); out = []
    for s in range(s0, s1 + 1):
        if s not in K.mids(): continue
        S = np.asarray(K.states(s, lambda *a, **k: None)); T = K.mids()[s]; tm = T - 2457000; O = K.tess(s); P, V = S[:3].astype(float), S[3:].astype(float); R = O(tm)[:, None]; D = P - R; d = np.sqrt((D**2).sum(0)); sun = K.sun_state(T)[0][0]
        r = np.sqrt(((P - sun[:, None])**2).sum(0)); m = K.vmag(o['H'], o['G'], o['kind'], r, d, np.linalg.norm(O(tm) - sun)); c = np.where((m < VM) & (d > 3))[0]
        fd = {k: K.field(s, 1, k) for k in (1, 2, 3, 4)}; W = {k: K.wcs_of(f) for k, f in fd.items()}; ts = np.linspace(fd[1]['t0'], fd[1]['t1'], 28)
        dt = ts - tm; G = -K.GMS * (P[:, c] - sun[:, None]) / r[c]**3; X = P[:, c, None] + V[:, c, None] * dt + .5 * G[..., None] * dt**2 - O(ts).T[:, None]; ra, dec = K.unit2sky(X.reshape(3, -1) / np.sqrt((X.reshape(3, -1)**2).sum(0))); on = {}
        cen = K.sky2unit(*np.array(W[1].all_pix2world(2047., 2047., 0))); near = (np.einsum('i,ijk->jk', cen, X / np.sqrt((X**2).sum(0))) > np.cos(np.deg2rad(18))).any(1)
        for k in W:
            x, y = [np.full(len(c) * len(ts), -1e4) for _ in range(2)]; g = np.repeat(near, len(ts)); x[g], y[g] = K.sky2pix(W[k], ra[g], dec[g]); x, y = x.reshape(len(c), -1), y.reshape(len(c), -1); on[k] = ((x > 0) & (x < 2047) & (y > 0) & (y < 2047), x, y)
        for a, b in ((3, 4), (1, 2), (1, 4), (2, 3)):
            both = (on[a][0].mean(1) > .1) & (on[b][0].mean(1) > .1)
            for j in np.where(both)[0]:
                _, x, y = on[a]; q = on[a][0][j]; v = np.hypot(np.gradient(x[j], ts), np.gradient(y[j], ts))[q].mean()
                if 6 <= v <= 18.4: out.append(dict(sector=s, a=a, b=b, name=str(o['name'][c[j]]), desig=str(o['desig'][c[j]]), V=round(float(m[c[j]]), 2), r=round(float(r[c[j]]), 1), rate=round(float(v), 1), share=[round(float(on[k][0][j].mean()), 2) for k in (a, b)])); print(out[-1], flush=True)
    return out


if __name__ == '__main__': main(*map(int, sys.argv[1:3]))
