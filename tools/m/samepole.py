"""Is a linked pair a catalogued object whose place along the orbit is wrong? Compares the plane and size of the joint orbit with every MPC orbit.
  PYTHONPATH=tools/p:tools/c python samepole.py FIELD1 MODE1 X1 Y1 FIELD2 MODE2 X2 Y2 OUT.json     run in a worktree of branch linker (code of session P)
Prints the orbit (heliocentric, ecliptic J2000) with the spread of 200 draws, and the MPC orbits with a over 6 au nearest in the pole of the orbit plane."""
import sys, json, numpy as np
a = sys.argv[1:]; sys.argv = ['x']
import third, lite
from lite import link, known
ts = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (0, 4)]; q, D, P = third.cloud(ts, 200)
E = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(E), np.sin(E)], [0, -np.sin(E), np.cos(E)]])
k = int(round(D.t0 - link.PT[0])); sun = link.PP[k, 0]; sv = (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2


def el(p):
    u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = R @ (D.o0 + u / p[4] - sun); v = R @ ((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - sv); GM = link.GM
    h = np.cross(x, v); r = np.linalg.norm(x); A = 1 / (2 / r - v @ v / GM); ev = np.cross(v, h) / GM - x / r; h /= np.linalg.norm(h); return [A, np.linalg.norm(ev), np.degrees(np.arccos(h[2])), np.degrees(np.arctan2(h[0], -h[1])) % 360, r, *h]


b = np.array(el(np.array(q['par']))); C = np.array([el(p) for p in P]); s = C.std(0)
print('t0 %.3f a %.2f +- %.2f e %.3f +- %.3f i %.3f +- %.3f node %.3f +- %.3f r %.2f +- %.2f' % ((D.t0,) + tuple(z for j in range(5) for z in (b[j], s[j]))))
json.dump(dict(t0=float(D.t0), chi2=q['chi2'], prob=q['prob'], elements=dict(zip(('a', 'e', 'i', 'node', 'r'), b[:5].tolist())), sd=dict(zip(('a', 'e', 'i', 'node', 'r'), s[:5].tolist())), tracks=a[:8]), open(a[8], 'w'), indent=1)
o = np.load(known.CACHE / 'orbits.npz'); X = o['P'] if 'P' in o else None
S = np.asarray(known.states(28)); sb = known.sun_state(known.mids()[28]); s0 = np.concatenate([np.asarray(z).ravel()[:3] for z in sb]) if isinstance(sb, tuple) else np.asarray(sb).ravel()
x = R @ (S[:3] - s0[:3, None]); v = R @ (S[3:] - s0[3:6, None]); GM = link.GM; h = np.cross(x.T, v.T); h /= np.linalg.norm(h, axis=1)[:, None]; r = np.linalg.norm(x, axis=0); A = 1 / (2 / r - (v**2).sum(0) / GM)
ang = np.degrees(np.arccos(np.clip(h @ b[5:8], -1, 1))); m = (A > 6) & (ang < 1.5); I = np.where(m)[0]; I = I[np.argsort(ang[I])][:12]; print(int(((A > 6)).sum()), 'orbits over 6 au;', int(m.sum()), 'within 1.5 deg of the pole')
for j in I: print('  ', o['name'][j], 'pole %.2f deg off, a %.2f, r then %.1f, H %.1f' % (ang[j], A[j], r[j], o['H'][j]))
