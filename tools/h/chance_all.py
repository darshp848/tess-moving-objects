"""Expected chance links of one peak with ALL other lists: every other peak moved to NS random places (session P's code).
cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/chance_all.py NS field:mode:x:y"""
import sys, numpy as np, link_all as A
L, P = A.load(); A.setup(L, P); A.NS = int(sys.argv[1])
for a in sys.argv[2:]:
    f, m, x, y = a.split(':'); t = min(L[f, m].pk['fwd'], key=lambda t: np.hypot(t['h']['x'] - float(x), t['h']['y'] - float(y))); s = L[f, m].meta['sector']
    o, tr = A.job((t['n'], [k for k, g in L.items() if hasattr(g, 'pk0') and g.meta['sector'] != s])); sh = [r for r in o if r['kind'] == 'shift']
    # links with known objects at their moved places are counted too, so this is on the high side
    print(f"{t['id']} z {t['h']['z']:.1f}: expected {len(sh) / A.NS:.3f} links with all lists together ({len(sh)} from {A.NS} random places per peak); as good as the real ones or better in T: {[(round(r['T'], 1), round(sum(q['T'] <= r['T'] for q in sh) / A.NS, 3)) for r in o if r['kind'] == 'real' and r['good']]}", flush=True)
