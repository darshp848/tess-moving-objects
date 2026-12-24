"""cmp.py FIT.npz NIGHT...: measured minus predicted place (arcsec) for the ground places of the nights given, and the 95% half axes of the prediction; NIGHT 'TESS' compares the three TESS tracks"""
import sys, json, numpy as np; sys.path[:0] = ['/home/user/pairA_data/linker/tools/c']; import orb
D = '/home/user/pairA_data/'; Z = np.load(sys.argv[1]); X, V = Z['X'][:600], Z['V'][:600]
for n in sys.argv[2:]:
    if n == 'TESS':
        import link, ephem
        for t in json.load(open(D + 'tracks.json'))['tracks']:
            L = t['line']; tt = np.linspace(L['start'], L['stop'], 9); r, d, _ = orb.seen(X, V, tt, ephem.tess(tt)); f = link.frame_at(L['ra'], L['dec']); K = np.array([np.polyfit(tt - tt.mean(), link.plane(link.unit(r[k], d[k]), f) * link.AS, 1) for k in range(200)]); print('  TESS JD %.1f: track minus orbit, place E %.1f N %.1f arcsec, motion %.2f %.2f arcsec/day; orbit scatter %.2f %.2f arcsec' % (tt.mean(), *(-K[0, 1]), *([L['rate_ra'], L['rate_dec']] - K[0, 0]), *K[:, 1].std(0)))
        continue
    for g in json.load(open(D + 'ground.json')):
        if g['key'][:10] != n: continue
        r, d, _ = orb.seen(X, V, *orb.ctio(g['jd'])); c = np.cos(np.radians(g['dec'])); e = np.c_[(r[:, 0] - r[0, 0]) * c, d[:, 0] - d[0, 0]] * 3600; w = 2.447 * np.sqrt(np.linalg.eigvalsh(np.cov(e.T))); print('  %s %s measured minus predicted E %.2f N %.2f arcsec; 95%% half axes %.2f x %.2f' % (g['key'], g['filt'], (g['ra'] - r[0, 0]) * c * 3600, (g['dec'] - d[0, 0]) * 3600, *w))
