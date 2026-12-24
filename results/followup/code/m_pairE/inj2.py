"""inj2.py NAME [NAME2]: artificial stars drawn from the region, at the same orbit offsets in both exposures of a night; full rule except the shifted regions. Low memory."""
import sys; from look2 import *
nms = sys.argv[1:]; rng = np.random.default_rng(11); MG = (20.5, 21., 21.5, 22.); NR = 8; PL = {}
F0 = Field(nms[0], 12); L = np.linalg.cholesky(F0.cov)
for m in MG:
    for rd in range(NR):
        P = []
        while len(P) < 10:
            u = rng.normal(size=2); z = L @ u
            if (u**2).sum() < LIM and all(np.hypot(*(z - v)) > 7 for v in P): P.append(z)
            elif rng.random() < .01: break
        PL[m, rd] = P
res = {}
for nm in nms:
    F = F0 if nm == nms[0] else Field(nm, 12); found = []; lost = {}
    for c in F.C:
        st, ns = inj_star.star(c, F.ccal, F.mb, F.cd)
        for (m, rd), P in PL.items():
            b = copy.copy(c); b.d = c.d.copy(); put = []
            for z, q in enumerate(P):
                x, y = map(float, c.pix(F.ra + q[0] / 3600 / F.cd + c.off[0] / 3600 / F.cd, F.dec + q[1] / 3600 + c.off[1] / 3600)); i, j = int(round(y)), int(round(x))
                if i < 15 or j < 15 or i > c.a.shape[0] - 16 or j > c.a.shape[1] - 16: continue
                t = sh(st, (y - i, x - j), order=3) * 10**(-.4 * (m + (F.dmb if 0 else 0) - c.zp)); t = t + rng.normal(size=t.shape) * np.sqrt(np.maximum(t, 0) / 3.7); b.d[i - 14:i + 15, j - 14:j + 15] += np.where(c.bad[i - 14:i + 15, j - 14:j + 15], 0, t); put.append((z, q))
            if not put: continue
            b.filter(); sr = F.sources(b); b.cov = None
            for z, q in put:
                h = [s for s in sr if np.hypot(s['e'] - q[0], s['n'] - q[1]) < .8]
                if h: s = max(h, key=lambda s: s['sn']); s['id'] = (m, rd, z); found.append(s)
            del b, sr; gc.collect()
    good = [s for s in found if not s['why']]; F.others(good); res[nm] = {s['id'] for s in good if not s['why']}
    print(nm, 'images of other nights', len(F.ot), {m: '%d of %d' % (sum(i[0] == m for i in res[nm]), sum(len(P) for (a, _), P in PL.items() if a == m)) for m in MG}, 'lost to: cheap tests', {w: sum(w in s['why'] for s in found if s not in good) for w in ('mag', 'width', 'catalog')}, 'other nights', sum('there on other nights' in s['why'] for s in good), 'few images', sum('few images' in s['why'] for s in good), flush=True)
    if nm == nms[0]: F0 = None
    F.C = []; del F; gc.collect()
if len(nms) > 1: u = set.union(*res.values()); print('either exposure', {m: '%d of %d' % (sum(i[0] == m for i in u), sum(len(P) for (a, _), P in PL.items() if a == m)) for m in MG})
print('peak memory GB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
