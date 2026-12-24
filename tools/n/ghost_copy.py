"""Worker N: could a peak of my two links be an electronic copy of a known moving object on the same camera?  Catalog version of test G1/G3 of `REVIEW-S11-FABLE.md` (branch `fable-s11`).
Rule, written before running (24 Dec 2026): a peak is flagged if one object of V < 17 on any CCD of its camera has the same row and the same readout index (copied or mirrored, outputs of 512 columns read from both sides) within 3 px for 20% or more of the sector.
A copy at the usual strength (below 1/300) of a V 21.7 to 22.3 peak needs a source brighter than about V 15.5 to 16; V 17 leaves room.
Control: the same with the path moved by 100, 200 and 300 rows up and down.  This looks only at catalogued objects, not at the pixels, and not at reflections in the optics.
usage: cd /home/user/rev; python /path/tools/n/ghost_copy.py"""
import json, sys, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = ['/home/user/rev/review/reversed', '/home/user/rev']
import asteroids as A
P = [('s0009_1_1', '', 313.4, 692.8), ('s0035_2_3', '', 1375.1, 540.1), ('s0005_1_1', '_slow', 697.3, 1203.0), ('s0032_1_1', '_slow', 696.3, 1275.2), ('s0062_2_4', '', 371.2, 1676.5), ('s0089_2_1', '', 926.3, 972.0)]  # S62 added 18:05 UTC, S89 18:58, same rule
def index(x): o = np.floor(x / 512); s = x - 512 * o; return np.where(o % 2 == 0, s, 511 - s)
F = R / 'results/part-c/copy_n.json'; out = json.load(open(F)) if F.exists() else []
for n, m, x, y in P:
    if any(o['peak'][0] == n + m for o in out): continue
    f = next(p for p in (R / 'results').glob(f'part-*/{n}{m}.json')); r = json.load(open(f)); h = min(r['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); s, cam, ccd = int(n[1:5]), int(n[6]), int(n[8]); L = []; cnt = 0
    for k in (1, 2, 3, 4):
        O = A.objects(s, cam, k); t = O['t']; ob = [o for o in O['obj'] if o['V'] < 17]; cnt += len(ob)
        if not ob: continue
        j = [o['j'] for o in ob]; X, Y = O['X'][:, j], O['Y'][:, j]; on = (X > 0) & (X < 2048) & (Y > 0) & (Y < 2048); q = A.peak_path(dict(h, tref=r['tref']), t, t[0], t[-1]); ip = index(q[:, 0])[:, None]; ix = index(np.where(on, X, 0))
        for sh in (0, 100, -100, 200, -200, 300, -300):
            for kind, d in (('copy', ix - ip), ('mirror', 511 - ix - ip)):
                fr = (on & (np.hypot(d, Y - q[:, 1:] - sh) < 3)).mean(0)
                if k == ccd: fr = np.where(np.nanmedian(np.hypot(X - q[:, :1], Y - q[:, 1:]), 0) < 5, 0, fr)
                i = int(fr.argmax()); L.append((sh, float(fr[i]), kind, k, ob[i]['name'], round(float(ob[i]['V']), 1)))
    own = max((l for l in L if l[0] == 0), key=lambda l: l[1]); con = max((l for l in L if l[0]), key=lambda l: l[1]); xx = A.peak_path(dict(h, tref=r['tref']), t, t[0], t[-1])[:, 0]
    out.append(dict(peak=[n + m, x, y], objects_V17=cnt, largest_share=round(own[1], 3), of=own[2:], flagged=own[1] >= .2, control_largest=round(con[1], 3), outputs=sorted(set(np.floor(xx / 512).astype(int).tolist())))); print(out[-1], flush=True)
json.dump(out, open(R / 'results/part-c/copy_n.json', 'w'), indent=1, default=str)
