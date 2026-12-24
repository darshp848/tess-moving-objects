"""Chance count c1 of session P (link_all.chance1) for single pairs: how many links with the other list one expects if its peaks lay at random places.
cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/chance_mine.py field:mode:x:y,field:mode[:x:y] ...
Second line per pair: the same with the reversed peaks of the other list turned into forward tracks."""
import sys, numpy as np, link_all as A
from link_all import desk
L, P = A.load(); A.setup(L, P)
for a in sys.argv[1:]:
    p, q = [s.split(':') for s in a.split(',')]; f = L[q[0], q[1]]; t = min(L[p[0], p[1]].pk['fwd'], key=lambda t: np.hypot(t['h']['x'] - float(p[2]), t['h']['y'] - float(p[3])))
    S = desk.Src(t, {f.meta['sector']: A.SECT[f.meta['sector']]}, 4.1 * A.s_d(t) + .4); nB = sum(not b['known'] for b in f.pk['fwd']); c = A.chance1(S, f, np.random.default_rng(1), n=12000, maxfit=100)
    save = f.pk['fwd']; f.pk['fwd'] = f.pk['rev']; r = A.chance1(S, f, np.random.default_rng(2), n=12000, maxfit=100); f.pk['fwd'] = save
    print(f"{t['id']} against {q[0]} {q[1]}: {nB} unmatched forward peaks there, {len(f.pk['rev'])} reversed. c1 = {c[0]:.4f} (counted {c[1]} links in {c[2]} fits); with the reversed peaks {r[0]:.4f} ({r[1]} in {r[2]})", flush=True)
