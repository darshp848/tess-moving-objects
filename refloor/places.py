"""Where the objects with a ground orbit are in every TESS sector. python refloor/places.py
States: identity-2:identity2/data/ground_orbits.json (barycentric ICRF, au, au/day). Output refloor/places.csv"""
import sys, json, csv, numpy as np
sys.path[:0] = ['.', 'tools/p', 'tools/c']
import lite, ahead
from lite import link, ephem, known
from search import orbit
def main():
    S = [int(s) for s in sorted(known.mids()) if s < 200]; ahead.headers(S, (1, 2, 3, 4), (1,)); G = json.load(open('refloor/ground_orbits.json')); out = []
    T = {s: (ahead.H[s, 1, 1]['t0'] + ahead.H[s, 1, 1]['t1']) / 2 + 2457000 for s in S if ahead.H.get((s, 1, 1))}; ss = [s for s in sorted(T) if T[s] + 14 < ephem._te[-1, 0]]
    for name, g in G.items():
        jd = g['epoch']; x, v = np.array(g['state'][:3]), np.array(g['state'][3:]); t0 = float(np.round(jd - link.PT[0]) + link.PT[0]); i = int(round(t0 - link.PT[0])); d = t0 - jd; a = sum(link.GM * m * (link.PP[i, j] - x) / np.linalg.norm(link.PP[i, j] - x)**3 for j, m in enumerate(link.MASS)); x = x + v * d + a * d * d / 2; v = v + a * d
        for s in ss:
            t = T[s] + np.array([-9., -.5, 0, .5, 9.]); U = []
            for q in t:
                ob = ephem.tess([q])[0]; lt = 0
                for _ in range(3): D = link.propagate(x, v, t0, np.array([q - lt]), link.PT[0], link.PP, link.MASS)[0, :3] - ob; lt = np.linalg.norm(D) / link.C
                U.append(D / np.linalg.norm(D))
            U = np.array(U)
            for c in (1, 2, 3, 4):
                z = ahead.cen(s, c, 1)
                if z is None or U[2] @ z[1] < np.cos(np.radians(28)): continue
                ahead.headers([s], (c,), (1, 2, 3, 4))
                for k in (1, 2, 3, 4):
                    z = ahead.cen(s, c, k)
                    if z is None or U[2] @ z[1] < np.cos(np.radians(9.5)): continue
                    X = np.array(known.sky2pix(z[0], *known.unit2sky(U.T))).T
                    if (X[2] > -20).all() and (X[2] < 2068).all(): r = dict(obj=name, sector=s, cam=c, ccd=k, x=round(X[2, 0], 1), y=round(X[2, 1], 1), vx=round(X[3, 0] - X[1, 0], 2), vy=round(X[3, 1] - X[1, 1], 2), x_a=round(X[0, 0]), y_a=round(X[0, 1]), x_b=round(X[4, 0]), y_b=round(X[4, 1]), delta=round(lt * link.C, 2)); out.append(r); print(r, flush=True)
    w = csv.DictWriter(open('refloor/places.csv', 'w'), list(out[0])); w.writeheader(); w.writerows(out)
main()
