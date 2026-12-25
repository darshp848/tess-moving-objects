"""How many sources are left in the night maps, and near which stars."""
import sys, gsum, zsum, glist, numpy as np, glob; from scipy.ndimage import maximum_filter
no = sys.argv[1]
class L(gsum.Run):
    def __init__(s):
        import cloud, json, os; s.no = no; s.C = glist.make(no); s.skip = {}; s.V = s.C.o['V']; s.L = [r for r in json.load(open(f'{zsum.S}cut/{no}/list.json')) if abs(r['t'] - s.C.mjd0) < 45]; s.load(None)
s = L()
for r, a, b, c, m in zip(s.L, s.A, s.B, s.cor, s.mem):
    H = a.shape[0] // 2; v = np.where(b > 0, a / np.sqrt(np.where(b > 0, b, 1)), 0); z = np.load(s.p(r)); fs = glob.glob(zsum.P + 'x') if 0 else sorted(glob.glob(f"{zsum.S}raw/gaia_*"), key=lambda f: abs(float(f.split('_')[-3]) - float(z['ra'])) + abs(float(f.split('_')[-2]) - float(z['de'])))[0]; G = np.load(fs); E = (G[:, 0] - z['ra']) * np.cos(np.radians(z['de'])) * 3600; N = (G[:, 1] - z['de']) * 3600
    print(r['name'][4:30], 'pix', v.size, 'std', round(float(v[b > 0].std()), 2), {t: (int((v > t).sum()), int((v < -t).sum())) for t in (4, 5, 6, 8, 10)}, 'masked %.2f' % (b == 0).mean())
    pk = np.argwhere((v == maximum_filter(v, 7)) & (v > 5)); pk = pk[np.argsort(-v[pk[:, 0], pk[:, 1]])][:12]
    for y, x in pk: d = np.hypot(E - (x - H), N - (y - H)); i = d.argmin(); print('   %.1f at %d %d; nearest star G %.1f at %.1f"; images' % (v[y, x], x - H, y - H, G[i, 4], d[i]), [round(float(s.iA[k][y, x] / np.sqrt(max(s.iB[k][y, x], 1e-9))), 1) for k, _ in m])
