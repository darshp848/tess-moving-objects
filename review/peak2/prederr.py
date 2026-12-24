"""Formal error of the early-only orbit's predicted places at the held-out image times, and its distance from the final orbit."""
import numpy as np, json, eph, lib
E = json.load(open(__import__('os').environ.get('ORB', 'orbit_early.json'))); F = json.load(open('orbit_theirs.json')); import os
Z = np.load(lib.W + os.environ.get('EX', 'ex_early_late') + '.npz'); t = Z['t']; ep = E['epoch_jd_tdb']
tdb, ob = eph.observer(t)
def sky(s):
    O = eph.Orbit(s, ep, tdb.min() - 5, tdb.max() + 5); return O.seen(tdb, ob)[:2]
s = np.array(E['state']); T = np.array(E['T']); Cy = np.array(E['cov_y']); ra, de = sky(s); rf, df = sky(F['barycentric_icrf_state_au_auday']); dE, dN = eph.off(ra, de, rf, df)
A = np.stack([np.c_[eph.off(*sky(s + T[:, k] * .2), ra, de)] / .2 for k in range(6)], 2)      # n,2,6
C = np.einsum('nik,kl,njl->nij', A, Cy, A); sg = np.sqrt(np.trace(C, axis1=1, axis2=2)); seas = np.floor((t - 2451545 - 182) / 365.25).astype(int) + 2000; out = {}
for u in np.unique(seas):
    m = seas == u; out[int(u)] = dict(images=int(m.sum()), early_minus_final_E=float(dE[m].mean()), early_minus_final_N=float(dN[m].mean()), formal_sigma_total=float(sg[m].mean()), sigma_E=float(np.sqrt(C[m, 0, 0]).mean()), sigma_N=float(np.sqrt(C[m, 1, 1]).mean()))
    print('season', u, {k: round(v, 3) for k, v in out[int(u)].items()})
print('largest formal sigma %.2f", largest early-minus-final %.2f"' % (sg.max(), np.hypot(dE, dN).max()))
json.dump(out, open('prederr_' + os.environ.get('EX', 'ex_early_late') + '.json', 'w'), indent=1)
