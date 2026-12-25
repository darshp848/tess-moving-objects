"""Chance for a source brighter than its own wide bundle: moved bundles, with every orbit left out that passes within 8 px of the source itself.  chance28.py NO SEC CAM CCD n"""
from second import *
no, ch, n = sys.argv[1], tuple(map(int, sys.argv[2:5])), int(sys.argv[5]); d = DATA / ('s%04d_%d_%d' % ch); meta = json.load(open(d / 'meta.json')); F = fld(d, 'slow', cols=tuple(meta['cols'])); b = Bnd(no, ch[0], n=n); V = View(b, meta); Q = V.q(F.t).astype('f4'); T = json.load(open(SC / ('p3_%s_%d_%d_%d.json' % (no, *ch))))['test']; k = [int(np.argmin(abs(np.array(F.t) - q))) for q in T['btjd']]; s = np.c_[T['x'], T['y']]; c = []
for o in offsets(F, Q, 300, 11): near = (np.hypot(*(Q[:, k] + o - s).transpose(2, 0, 1)) < 8).any(1); z = (zr(*raw(F, Q, o), T['lim']) - T['m']) / T['sd']; z[near] = np.nan; c.append(float(np.nanmax(z)))
c = np.array(c); r = dict(moved=len(c), pct_50_95_max=np.percentile(c, [50, 95, 100]).round(2).tolist(), chance=round(float((1 + (c >= T['best']).sum()) / (1 + len(c))), 4)); print(r); f = SC / ('p3_%s_%d_%d_%d.json' % (no, *ch)); J = json.load(open(f)); J['chance_without_source'] = r; json.dump(J, open(f, 'w'))
for o in known.load_known(*ch):
    if len(o.get('track', [])) > 1:
        a = np.array(o['track']); q = np.hypot(np.interp(T['btjd'], a[:, 0], a[:, 1], np.nan, np.nan) - s[:, 0], np.interp(T['btjd'], a[:, 0], a[:, 2], np.nan, np.nan) - s[:, 1])
        if np.nanmin(np.r_[q, 1e9]) < 15: print('listed object near:', o['name'], o['V'], o['r_au'], q)
