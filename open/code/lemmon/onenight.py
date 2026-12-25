"""One unused night read at the places of the narrowed orbits: python onenight.py C5 20210511"""
import sys, os, json, numpy as np, glist, gprep, gsum, zsum, cloud; from scipy.ndimage import binary_dilation, maximum_filter
no, day = sys.argv[1:3]; Q = json.load(open(f'{glist.P}{no}_narrow.json')); P = np.array(Q['p']); C = glist.make(no, n=max(len(P), 10)); C.p = P; C.S = cloud.orbit.pack(C.fr, P, np.zeros(len(P))); C.span = 0; C.reach(130); L = [v for v in Q['images'] if f'_{day}_' in v['name']]
tag = f'{no}_{day}'; d = f'{glist.P}cut/{tag}'; os.makedirs(d, exist_ok=True)
if not os.path.exists(d + '/list.json'): o, i = gprep.night(no, L, C, d, print); print(i, [(q['m5'], q['fwhm'], q['left']) for q in o]); json.dump(o, open(d + '/list.json', 'w'))
class R(gsum.Run):
    def __init__(s): s.no = tag; s.C = C; s.skip = {}; s.V = C.o['V']; s.L = json.load(open(d + '/list.json')); s.load(None); s.half = [q.shape[0] // 2 for q in s.A]
s = R(); a, b = s.A[0], s.B[0]; H = s.half[0]; t = s.L[0]['t']; z = np.load(s.p(s.L[0])); ra, de = C.places(t, 'g96'); x, y = (ra - z['ra']) * np.cos(np.radians(z['de'])) * 3600, (de - z['de']) * 3600; v = np.where(b > 0, a / np.sqrt(np.where(b > 0, b, 1)), 0)
g = np.random.default_rng(1); k = g.integers(len(x), size=(20000, 2)); w = g.random(20000); q = np.r_[np.c_[x, y]]; o = np.argsort(x); X = np.interp(np.linspace(0, len(x) - 1, 3000), np.arange(len(x)), x[o]); Y = np.interp(np.linspace(0, len(x) - 1, 3000), np.arange(len(x)), y[o]); m = np.zeros(v.shape, bool)
for u, w in ((x, y), (X, Y)): i, j = np.rint(u).astype(int) + H, np.rint(w).astype(int) + H; ok = (i > 3) & (j > 3) & (i < 2 * H - 3) & (j < 2 * H - 3); m[j[ok], i[ok]] = True
yy, xx = np.mgrid[-3:4, -3:4]; m = binary_dilation(m, xx ** 2 + yy ** 2 <= 9); pk = np.argwhere((v == maximum_filter(v, 5)) & m & (v > 3)); pk = pk[np.argsort(-v[pk[:, 0], pk[:, 1]])]; print('region pixels', m.sum(), 'on good pixels %.2f' % (b[m] > 0).mean(), 'expected S/N %.1f' % zsum.exp_sn(C.o['V'] - .2, b), 'night noise', s.noise)
for j, i in pk[:6]: e = np.hypot(x - (i - H), y - (j - H)); print('S/N %.2f' % v[j, i], 'G %.2f' % (25 - 2.5 * np.log10(a[j, i] / b[j, i])), 'RA Dec %.5f %.5f' % (z['ra'] + (i - H) / 3600 / np.cos(np.radians(z['de'])), z['de'] + (j - H) / 3600), 'from middle', i - H, j - H, 'nearest orbit %.1f"' % e.min(), 'images', [round(float(s.iA[n][j, i] / np.sqrt(max(s.iB[n][j, i], 1e-9))), 1) for n, _ in s.mem[0]])
c = []
for sy in range(-H, H, 9):
    for sx in range(-100, 101, 50):
        q = np.roll(m, (sy, sx), (0, 1)); jj, ii = np.nonzero(m); jj, ii = jj + sy, ii + sx; ok = (jj >= 0) & (ii >= 0) & (jj < v.shape[0]) & (ii < v.shape[1])
        if ok.mean() > .85 and abs(sy) > 40: c.append(v[jj[ok], ii[ok]].max())
c = np.array(c); top = v[m].max(); print('moved regions', len(c), 'as high', int((c >= top).sum()), 'median best %.2f' % np.median(c), 'top', np.sort(c)[-4:].round(1), 'best here %.2f' % top)
