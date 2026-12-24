"""Link a few peaks with every other peak list, earlier or later, with session P's own code (tools/p on branch linker, not changed).
cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/link_mine.py field:mode:x:y ...
Prints links that pass P's version-2 test, with the number of links from shifted places (4 per pair of lists) as the chance rate."""
import sys, json, time, numpy as np
import link_all as A
L, P = A.load(); A.setup(L, P); info = {t['n']: t for t in P}; print(len(L), 'lists', len(P), 'peaks', flush=True)
for a in sys.argv[1:]:
    f, m, x, y = a.split(':'); t = min(L[f, m].pk['fwd'], key=lambda t: np.hypot(t['h']['x'] - float(x), t['h']['y'] - float(y))); t0 = time.time(); s = L[f, m].meta['sector']
    todo = [k for k, g in L.items() if hasattr(g, 'pk0') and g.meta['sector'] != s]; o, tr = A.job((t['n'], todo)); R = [r for r in o if r['kind'] == 'real' and r['good']]; sh = [r for r in o if r['kind'] == 'shift']
    print(f"\n{t['id']} z {t['h']['z']:.1f} known {t['known']}: {len(tr)} lists tried, {len(R)} links, expected by chance {len(sh) / A.NS:.2f} ({len(sh)} from {A.NS} shifts), {time.time() - t0:.0f} s", flush=True)
    for r in sorted(R, key=lambda r: r['T']):
        b = info[r['nb']]; print(f"   {b['id']} z {b['h']['z']:.1f} v {np.hypot(b['h']['vx'], b['h']['vy']):.2f} T {r['T']:.1f} prob {r['prob']:.3f} r {r['r']:.1f} a {r['a']:.1f} e {r['e']:.2f} i {r['i']:.1f} q {r['q']:.1f} dV {r['dV']} known {b['known']}")
