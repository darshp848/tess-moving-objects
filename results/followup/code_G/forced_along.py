"""Session G: forced sum with a free shift ALONG the predicted track (for an orbit whose error along the track is not small): rule for p3 in s0013_1_3_rules_G.txt.
forced_along.py STRIP.npz FIT.json : best S/N over shifts of -6 to +6 px along the track (steps 0.5); the shifted-track null gets the same 25 trials each."""
import sys, json, numpy as np, forced as Fd
d = np.load(sys.argv[1]); F = json.load(open(sys.argv[2])); Z = d['cube']; t = d['btjd']; y0 = int(d['y0']); sec, cam, ccd = int(d['sector']), int(d['cam']), int(d['ccd'])
X, Y, D = Fd.track(F, sec, cam, ccd, t); xlo = max(0, int(X.min()) - 190); xhi = min(2048, int(X.max()) + 190); R, S, tb, info = Fd.clean2(Z, t, xlo, xhi, NZ=(d['noise'] if 'noise' in d.files else None)); X, Y, D = Fd.track(F, sec, cam, ccd, tb); x, y = X - xlo, Y - y0
u = np.array([x[-1] - x[0], y[-1] - y[0]]); u /= np.linalg.norm(u); sh = np.arange(-6, 6.01, .5)
def best(dx, dy):
    v = [(Fd.summ(R, S, x + dx + s * u[0], y + dy + s * u[1])[:2], s) for s in sh]; return max(v, key=lambda q: q[0][0])
(sn, fl), s0 = best(0, 0); on = Fd.summ(R, S, x, y)[:2]; nul = []
for dx in range(-160, 161, 8):
    for dy in range(-14, 15, 4):
        if abs(dx) < 16 and abs(dy) < 6: continue
        if (y + dy).min() < 6 or (y + dy).max() > R.shape[1] - 7: continue
        nul.append(best(dx, dy)[0][0])
nul = np.array(nul); across = max(((Fd.summ(R, S, x + s0 * u[0] - a * u[1], y + s0 * u[1] + a * u[0])[0], a) for a in np.arange(-2, 2.01, .5)))
print(json.dumps(dict(sector=sec, cam=cam, ccd=ccd, x_mid=float(np.median(X)), y_mid=float(np.median(Y)), dist_from_tess=D, on_track_no_shift=dict(sn=float(on[0]), flux=float(on[1])), best_along=dict(sn=float(sn), flux_e_s=float(fl), shift_px=float(s0), shift_days=float(s0 / np.hypot(np.gradient(x, tb).mean(), np.gradient(y, tb).mean()))), across_at_best=dict(sn=float(across[0]), offset_px=float(across[1])), null_n=len(nul), null_median=float(np.median(nul)), null_max=float(nul.max()), null_as_high=int((nul >= sn).sum()), **info)))
