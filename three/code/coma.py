"""Faint coma: light of the object in a ring 1.5 to 3 star widths (FWHM) around it, minus that of stars scaled to the same peak. three/RULES.md, job 3. coma.py OBJ [minSN]
Ring and core are plain sums; stars: Gaia G 17 to 20 of the chip, lone (no source of S/N 5 in the ring), at least 15. Result in units of the object's light (all light of a star = 1)."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie; from final3 import fixfit
S = os.environ['S']; K = sys.argv[1]; J = json.load(open('../positions.json')); out = []
def one(p):
    C = imgs.Chip(f"decam-{p['expnum']}-{p['chip']}", 25.); tie.prepare(C, None, 60); w = C.fwhm / C.px; R = int(3.2 * w + 3); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; ny, nx = C.a.shape
    def prof(x, y):
        i, j = int(round(x)), int(round(y))
        if not (R < i < nx - R - 1 and R < j < ny - R - 1): return None
        b = C.a[j - R:j + R + 1, i - R:i + R + 1]; ok = ~C.bad[j - R:j + R + 1, i - R:i + R + 1]; q = fixfit(C, x, y)
        if not q: return None
        d = np.hypot(xx - (q[0] - i), yy - (q[1] - j)); ring = (d >= 1.5 * w) & (d < 3 * w); core = d < .8 * w; far = (d >= 3 * w)
        if ok[ring].mean() < .97 or not ok[core].all(): return None
        return b[core].sum(), b[ring & ok].mean() * ring.sum(), ring.sum(), np.nanmax(np.where(ring, C.sn[j - R:j + R + 1, i - R:i + R + 1], -9)), q[2]
    o = C.pix(p['ra_deg'], p['dec_deg'])[0]; T = prof(*o)
    if T is None: return dict(image=p['image'], note='masked pixels or edge')
    st = []
    for (x, y), m in zip(C.pix(C.G_[:, 0], C.G_[:, 1]), C.G_[:, 2]):
        if 17 < m < 20:
            q = prof(x, y)
            if q and q[4] / C.rms > 100:
                d = np.hypot(*(np.c_[C.pix(C.G_[:, 0], C.G_[:, 1])] - [x, y]).T); lone = (np.sort(d)[1] > 4 * w); lone and st.append((q[1] / q[0], q[0] / q[4]))
    st = np.array(st); r0 = np.median(st[:, 0]); e0 = 1.4826 * np.median(abs(st[:, 0] - r0)) / np.sqrt(len(st)); rng = np.random.default_rng(1); B = []           # blank rings: the true scatter of a ring sum, faint sources included
    while len(B) < 300:
        x, y = rng.uniform(R + 2, nx - R - 2), rng.uniform(R + 2, ny - R - 2); i, j = int(x), int(y)
        if np.isnan(C.sn[j - 2:j + 3, i - 2:i + 3]).any() or np.nanmax(C.sn[j - 2:j + 3, i - 2:i + 3]) > 3: continue
        b = C.a[j - R:j + R + 1, i - R:i + R + 1]; ok = ~C.bad[j - R:j + R + 1, i - R:i + R + 1]; d = np.hypot(xx, yy); g = (d >= 1.5 * w) & (d < 3 * w)
        if ok[g].mean() > .97 and np.nanmax(np.where(g, C.sn[j - R:j + R + 1, i - R:i + R + 1], -9)) < 5: B.append((b[g & ok].mean() * g.sum(), b[d < .8 * w].sum()))
    B = np.array(B); m0 = np.median(B[:, 0]); sb = 1.4826 * np.median(abs(B[:, 0] - m0)); sc = 1.4826 * np.median(abs(B[:, 1] - np.median(B[:, 1]))); core = T[0] - np.median(B[:, 1]); tot = core / np.median(1 / (1 / st[:, 1])) ; tot = T[4]
    ex = T[1] - m0 - r0 * core; er = np.sqrt(sb**2 + (r0 * sc)**2 + (e0 * core)**2); return dict(image=p['image'], band=p['band'], sn=p['sn'], fwhm=round(C.fwhm, 2), stars=len(st), ring_source_sn=round(float(T[3]), 1), extra=round(float(ex / tot), 3), error=round(float(er / tot), 3), sigma=round(float(ex / er), 1), use=bool(T[3] < 5 and len(st) >= 15), star_ring=round(float(r0), 3), ring_arcsec=[round(1.5 * C.fwhm, 1), round(3 * C.fwhm, 1)])
mn = float(sys.argv[2]) if len(sys.argv) > 2 else 9
for p in J[K]['positions']:
    if p['sn'] < mn or p['stn'] != 'W84' or not p.get('expnum'): continue
    try: r = one(p)
    except Exception as e: r = dict(image=p['image'], note=repr(e)[:80])
    out.append(r); print(r, flush=True)
U = [r for r in out if r.get('use')]
if U: w = np.array([1 / r['error']**2 for r in U]); x = np.array([r['extra'] for r in U]); m, e = float((w * x).sum() / w.sum()), float(w.sum()**-.5); print(K, 'sum: extra light %.3f +- %.3f of the object (%.1f sigma), %d images; 3-sigma limit %.3f' % (m, e, m / e, len(U), max(m, 0) + 3 * e)); json.dump(dict(object=K, images=out, extra=m, error=e, limit3=max(m, 0) + 3 * e), open(f'../results/coma_{K}.json', 'w'), indent=0)
