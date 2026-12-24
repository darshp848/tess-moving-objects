"""kbcore.c against KBMOD's own processor loop on made-up images with gaps: same best list for every pixel. Runs in seconds."""
import os, sys, numpy as np
os.environ['KBFAST'] = '1'; sys.path.insert(0, '/opt/b/search'); sys.argv = ['x']
import kbrun, kbmod.search as kb
r = np.random.default_rng(1); T, H, W = 40, 80, 80; t = np.sort(r.uniform(-13, 13, T)); t = np.r_[0., t[1:]]; phi = r.uniform(.5, 2, (T, H, W)).astype('f4'); psi = (r.normal(size=phi.shape) * np.sqrt(phi)).astype('f4'); bad = r.random(phi.shape) < .1
for i in range(T): psi[i, int(40 + .7 * t[i]), int(35 - .9 * t[i])] += 3
sci = np.where(bad, np.nan, psi / phi).astype('f4'); var = np.where(bad, np.nan, 1 / phi).astype('f4'); kbrun.CUR.update(P=np.where(bad, 0, psi).astype('f4'), F=np.where(bad, 0, phi).astype('f4'), M=(~bad).astype('u1'))
kbrun.CFG['near_dup_thresh'] = 1; V = [kb.Trajectory(vx=float(a), vy=float(b)) for a in np.arange(-1.5, 1.51, .3) for b in np.arange(-1.5, 1.51, .3)]; R = []
for C in (kb.StackSearch, kbrun.fast_module(kb).StackSearch):
    s = C(list(sci), list(var), [np.ones((1, 1), 'f4')] * T, t, -1); s.set_min_obs(20); s.set_min_lh(2.5); s.set_results_per_pixel(8); s.set_start_bounds_x(24, 56); s.set_start_bounds_y(24, 56); s.search_all(V, False); L = s.get_all_results(); R.append({(q.x, q.y, round(q.vx, 3), round(q.vy, 3)): (q.lh, q.obs_count) for q in L})
a, b = R; print(len(a), len(b), 'only in one:', len(set(a) ^ set(b)), 'largest lh difference:', max(abs(a[k][0] - b[k][0]) for k in set(a) & set(b)), 'obs equal', all(a[k][1] == b[k][1] for k in set(a) & set(b))); print(max(a, key=lambda k: a[k][0]), max(b, key=lambda k: b[k][0]))
