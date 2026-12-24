"""Claim 4 (e): the record's ZTF orbit, moved with my integrator, against the TESS track of S7 1-4 (783.8, 1741.8); and TNO-8 control (335.8, 1813.4) with its record's state if present."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import orb
for nm, x, f in (('claim 4 (784,1742)', 783.8, 's0007_784_1742_ztf.json'), ('control TNO-8 (336,1813)', 335.8, 's0007_336_1813_ztf.json')):
    d = json.load(open('/home/user/tess-moving-objects/results/followup/' + f))[-1]['fit']; d = eval(d) if isinstance(d, str) else d; X = np.array(d['barycentric_icrf_state']); jd0 = d['epoch_jd_tdb']
    tr = orb.track('s0007_1_4_slow', x); T = orb.tess_obs(tr); ft = orb.Fit(T, jd0); R, dx, dy = ft.res(np.atleast_2d(X)); el = orb.elements(X, jd0)
    print(nm, {k: round(float(v), 4) for k, v in el.items()}); print('  TESS track minus orbit: E', np.round(-dx[0], 1), 'N', np.round(-dy[0], 1), 'max %.1f arcsec, mean E %.1f N %.1f' % (np.hypot(dx[0], dy[0]).max(), -dx[0].mean(), -dy[0].mean()))
    # rate comparison
    t = np.array([o[0] for o in T]); pe = np.polyfit(t, -dx[0], 1); pn = np.polyfit(t, -dy[0], 1); print('  rate difference: E %.2f N %.2f arcsec/day' % (pe[0], pn[0]))
    Tj = orb.Traj(X, jd0, 2458300., 2461420.)
    for s, jd in ((34, 2459242.), (61, 2459976.), (88, 2460705.)):
        E = orb.earth(np.array([jd])).T; ra, de, r = Tj.sky(np.array([jd]), E); print('  near Sector %d (JD %.0f): RA %.4f Dec %.4f, r_helio %.2f' % (s, jd, ra[0, 0], de[0, 0], np.linalg.norm(Tj.pos(np.array([jd]))[0, 0] - orb.body(10, jd))))
