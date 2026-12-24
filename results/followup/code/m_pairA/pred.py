"""pred.py CLOUD KEY...: predicted places from a cloud"""
import sys, json, numpy as np, orb; Z = np.load(sys.argv[1]); T = {t['key']: t for t in json.load(open('/home/user/pairA_data/targets.json'))}
for k in (sys.argv[2:] or list(T)):
    t = T[k]; r, d, _ = orb.seen(Z['X'], Z['V'], *orb.ctio(t['jd'])); a, b, e, c = orb.ell(r[:, 0], d[:, 0]); w, U = np.linalg.eigh(c + np.eye(2) * .04); print(f"{k} {t['filt']} RA {a:.6f} Dec {b:.6f} 95% half axes {max(1, 2.447*w[0]**.5):.1f} x {max(1, 2.447*w[1]**.5):.1f} arcsec PA {np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180:.0f}")
