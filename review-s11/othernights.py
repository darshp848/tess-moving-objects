"""Step 5, amendment 5: other DECam nights along the path. (A) bright point source, (B) faint source at the three-epoch place."""
import json, glob, numpy as np, decam as dc
from astropy.table import Table
from scipy.ndimage import maximum_filter
ps = json.load(open('othernights_pred.json'))
REG = {k.split()[1]: v for k, v in json.load(open('regcheck.json')).items() if k.startswith('night')}   # absolute offset of the target frame against the DR10 coadd (arcsec, grid x, dec)
from scipy.signal import fftconvolve
def reloff(a, b, hw=25):
    c0 = dc.N // 2; A = np.clip(a[c0 - 250:c0 + 250, c0 - 250:c0 + 250], 0, 20); B = np.clip(b[c0 - 250:c0 + 250, c0 - 250:c0 + 250], 0, 20)
    cc = fftconvolve(A, B[::-1, ::-1], mode='same'); k = cc[250 - hw:250 + hw + 1, 250 - hw:250 + hw + 1]; j = np.unravel_index(np.argmax(k), k.shape); return (j[1] - hw), (j[0] - hw)
BR = dict(g=21.5, r=20.9, i=20.7, z=20.6); FA = dict(g=0.30, r=0.49, i=0.49, z=0.49); RD0 = 17.12 * 16.17
places = [l.split() for l in open(dc.DD + 'other_tiles.txt')]
out = []
rng = np.random.default_rng(9)
for h in ps:
    pl = [p for p in places if abs(float(p[1]) - h['two']['ra']) < 0.01 and abs(float(p[2]) - h['two']['dec']) < 0.01][0]
    dirs = glob.glob(dc.DD + f'n_night_{pl[0]}/*/')
    if not dirs: print('no tile for', h['expnum']); out.append(dict(expnum=h['expnum'], error='no cutout')); continue
    ra0, de0 = h['two']['ra'], h['two']['dec']; band = h['band']
    t = Table.read(glob.glob(dirs[0] + 'survey-ccds*')[0])
    img, wt, meta = dc.load_exposure(h['expnum'], h['ccd'], ra0=ra0, de0=de0, dirs=dirs)
    if meta is None: print('frame not in cutout', h['expnum'], h['ccd']); out.append(dict(expnum=h['expnum'], error='frame not in cutout')); continue
    f, var, good = dc.prep(img, wt, meta); n, d = dc.mf(f, var, good, meta['fwhm'] / 2.355)
    ok = d > 0.5 * np.median(d[d > 0]); ft = n / np.maximum(d, 1e-30); et = 1 / np.sqrt(np.maximum(d, 1e-30))
    # references: other epochs
    dropped = []
    def refstack(sameband):
        num = 0; den = 0; k = 0
        for r in t:
            if abs(float(r['mjd_obs']) - h['mjd']) < 0.5: continue
            if sameband and str(r['filter']).strip() != band: continue
            im2, w2, m2 = dc.load_exposure(int(r['expnum']), str(r['ccdname']).strip(), ra0=ra0, de0=de0, dirs=dirs)
            if m2 is None: continue
            f2, v2, g2 = dc.prep(im2, w2, m2); n2, d2 = dc.mf(f2, v2, g2, m2['fwhm'] / 2.355)
            ox, oy = reloff(np.where(ok, ft, 0), np.where(d2 > 0, n2 / np.maximum(d2, 1e-30), 0))
            if abs(ox) > 1 or abs(oy) > 1: dropped.append(int(r['expnum'])); continue
            num = num + n2; den = den + d2; k += 1
        return (num, den, k)
    num, den, nref = refstack(True); same = True
    if nref == 0: num, den, nref = refstack(False); same = False
    if nref > 0: rok = den > 0.3 * np.median(den[den > 0]); fr = np.where(rok, num / np.maximum(den, 1e-30), 0); er = np.where(rok, 1 / np.sqrt(np.maximum(den, 1e-30)), np.inf)
    else: rok = np.zeros_like(ok); fr = np.zeros_like(ft); er = np.full_like(ft, np.inf)
    scale = (RD0 / (h['two']['r'] * h['two']['delta'])) ** 2
    Fb = 10 ** (-0.4 * (BR[band] - 22.5)) * scale; Ff = FA[band] * scale
    def region(key, lim, pad):
        C = np.array(h[key]['cov']) + pad ** 2 * np.eye(2); Ci = np.linalg.inv(C)
        rg = REG.get(str(h['expnum']), [0, 0, 0])   # features of this frame sit at (grid x + rg[0], dec + rg[1]) against the true sky
        dx = dc.XI - (h[key]['ra'] - ra0) * np.cos(np.radians(de0)) * 3600 + rg[0]; dy = dc.ETA - (h[key]['dec'] - de0) * 3600 - rg[1]
        return (Ci[0, 0] * dx * dx + 2 * Ci[0, 1] * dx * dy + Ci[1, 1] * dy * dy) <= lim
    # (A) bright
    regA = region('two', 13.8, 3.0)
    pk = (ft == maximum_filter(ft, size=9)) & ok & (ft / et > 8) & (ft > 0.3 * Fb)
    cand = pk & regA & ~((fr > 0.3 * ft) & rok)
    static_bright = pk & regA & (fr > 0.3 * ft) & rok
    blind = float(((fr > 0.15 * Fb) & rok & regA).sum() / max(regA.sum(), 1)); cover = float((ok & regA).sum() / max(regA.sum(), 1)); refcover = float((rok & regA).sum() / max(regA.sum(), 1))
    lst = [dict(xi=float(dc.XI[y, x]), eta=float(dc.ETA[y, x]), flux=float(ft[y, x]), mag=float(22.5 - 2.5 * np.log10(ft[y, x])), sn=float(ft[y, x] / et[y, x]), ref=float(fr[y, x])) for y, x in zip(*np.where(cand))]
    # (B) faint
    regB = region('three', 11.8, 2.0)
    zmap = np.where(ok, (ft - fr) / np.sqrt(et ** 2 + np.where(np.isfinite(er), er, 0) ** 2), -99) if nref > 0 else np.where(ok, ft / et, -99)
    zmap = np.where((fr > 0.3 * np.abs(ft)) & rok & (fr / np.maximum(er, 1e-9) > 3), -99, zmap)   # static source there
    vals = zmap[ok & (zmap > -90)]; sp = 1.4826 * np.median(np.abs(vals - np.median(vals))); zmap = np.where(zmap > -90, (zmap - np.median(vals)) / sp, -99)
    zt = float(zmap[regB].max()) if regB.any() else None; yb, xb = np.unravel_index(np.argmax(np.where(regB, zmap, -99)), zmap.shape)
    ys, xs = np.where(regB); oy = ys - int(ys.mean()); ox = xs - int(xs.mean()); vy, vx = np.where(ok); nullv = []
    for _ in range(300):
        k = rng.integers(len(vy)); yy = vy[k] + oy; xx = vx[k] + ox
        if yy.min() < 0 or xx.min() < 0 or yy.max() >= dc.N or xx.max() >= dc.N: continue
        if ok[yy, xx].mean() < 0.9 or np.hypot(vy[k] - ys.mean(), vx[k] - xs.mean()) * dc.PIX < 15: continue
        nullv.append(zmap[yy, xx].max())
    nullv = np.array(nullv); p = float((nullv >= zt).mean()) if len(nullv) else None
    rec = dict(reg_offset=REG.get(str(h['expnum'])), refs_left_out=sorted(set(dropped)), expnum=h['expnum'], band=band, mjd=h['mjd'], exptime=h['exptime'], fwhm=meta['fwhm'], depth5=float(22.5 - 2.5 * np.log10(5 * np.median(et[ok]))), n_ref=nref, ref_same_band=same, bright_expected=float(Fb), bright_expected_sn=float(Fb / np.median(et[ok])), A_cover=cover, A_ref_cover=refcover, A_blind=blind, A_candidates=lst, A_static_bright=int(static_bright.sum()),
               faint_expected=float(Ff), faint_expected_sn=float(Ff / np.median(et[ok])), B_z=zt, B_flux=float(ft[yb, xb]), B_err=float(et[yb, xb]), B_ref=float(fr[yb, xb]), B_xi=float(dc.XI[yb, xb]), B_eta=float(dc.ETA[yb, xb]), B_p=p, B_n_null=int(len(nullv)), B_region_px=int(regB.sum()), spread=float(sp))
    out.append(rec); print(json.dumps(rec), flush=True)
    json.dump(out, open('step5_othernights_fixed.json', 'w'), indent=1)
