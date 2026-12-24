"""S/N of the planted objects on their true paths in each sector: what could the sum of three sectors reach at best?"""
import json, numpy as np
from three import joint3 as J
from three.plant import span
from three.evaluate import v50, best, Tr, V, n, J as Jf
L = Jf('planted.json')['objects']; S = [J.Sector(f, '_inj') for f in J.FIELDS]; orb = J.orbit.Orbits(np.array([o['state'] for o in L]), np.array([o['jd'] for o in L]), *span([s.chip for s in S]), h=8.); z, a = [], []
for s in S: q, w = s.z(s.chip.nodes(orb, s.tn)); z.append(q); a.append(w)
z, a = np.array(z), np.array(a); zj = J.total(z, a)[0]; json.dump(dict(z=z.round(2).tolist(), joint=zj.round(2).tolist()), open('results/three/true_path.json', 'w'))
A = best(Jf('../../data/s0019_1_4/summary_inj.json')['fwd'], Tr[0]); b, c = [best(Jf(f'blind_s{s:04d}.json'), t) for s, t in ((59, Tr[1]), (73, Tr[2]))]; P = (A >= 6.5) & (np.maximum(b, c) >= 6.5); v0 = v50(P, V)[0]; rng = np.random.default_rng(5); K = [rng.integers(n, size=n) for _ in range(200)]; b0 = np.array([v50(P[k], V[k])[0] for k in K]); top = np.sort(z, 0)
def show(t, g): d = np.array([v50(g[k], V[k])[0] for k in K]) - b0; print(f'{t:58} {g.sum():4} V50 {v50(g, V)[0]:.3f} gain {v50(g, V)[0]-v0:+.3f} +- {np.nanstd(d):.3f}', flush=True)
show('present rule', P)
for l in (9.5, 10.5): show(f'joint {l}, no first line (not a possible search)', zj >= l); show(f'joint {l}, best sector 6.0', (zj >= l) & (top[2] >= 6)); show(f'joint {l}, best sector 6.0, others 3', (zj >= l) & (top[2] >= 6) & (top[0] >= 3)); show(f'joint {l}, first sector 6.0, others 3', (zj >= l) & (z[0] >= 6) & (z[1:].min(0) >= 3))
show('any two of three 6.5, blind', (A >= 6.5).astype(int) + (b >= 6.5) + (c >= 6.5) >= 2)
