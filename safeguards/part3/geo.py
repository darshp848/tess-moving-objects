"""Lists, headers and paths of all sectors."""
import sys; from common import *
for n in sys.argv[1:] or OBJ:
    s = OBJ[n][0]
    for c in (1, 2, 3, 4): refhdr(s, c)
    P = Path_(n); t = np.linspace(P.tref - P.half, P.tref + P.half, 200); q = P(t); on = (q > -.5).all(1) & (q < 2047.5).all(1)
    print(n, 'frames', len(frames(s, 1)), 'tref %.3f half %.2f' % (P.tref, P.half), 'ends miss %.2f' % P.ends_miss, 'x %.0f..%.0f y %.1f..%.1f' % (q[0, 0], q[-1, 0], q[:, 1].min(), q[:, 1].max()), 'on CCD %.2f' % on.mean(), 'outputs', sorted(set(ridx(q[on, 0])[0].tolist())), flush=True)
