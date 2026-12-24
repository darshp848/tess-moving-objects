"""Stack ZTF difference cutouts along a one-parameter family of orbits. zstack.py out.npz list1.json dir1 [list2.json dir2 ...]"""
import sys, json, os, numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
NL = int(os.environ.get('NL', 1300)); PERP = np.arange(-102, 102.01, .5)
num = np.zeros((NL, len(PERP))); den = np.zeros_like(num); used = []; per = []
lists = [(json.load(open(sys.argv[i])), sys.argv[i + 1]) for i in range(2, len(sys.argv), 2)]
for L, D in lists:
    for r in L:
        f = f"{D}/{r['name']}.fits"
        if not os.path.exists(f) or (os.environ.get('FILT') and r['filt'] != os.environ['FILT']): continue
        try: h = fits.open(f)[-1]; d = h.data.astype(float); hd = h.header; w = WCS(hd)
        except Exception as e: print('bad', r['name'], e); continue
        if d.ndim != 2 or (np.isfinite(d) & (np.abs(np.nan_to_num(d)) < 1000)).mean() < .05: continue
        sig = max(hd.get('SEEING', r['seeing']), 1.2) / 2.355; ok = np.isfinite(d) & (np.abs(np.nan_to_num(d)) < 1000); med = np.nanmedian(d[ok]); a = np.where(ok, d - med, 0.)
        wt = gaussian_filter(ok.astype(float), sig); F = gaussian_filter(a, sig) * 4 * np.pi * sig**2; F[wt < .9] = np.nan
        n = 1.4826 * np.nanmedian(np.abs(F - np.nanmedian(F))); sn = F / n; bad = maximum_filter(np.nan_to_num(np.abs(sn), nan=99) > 6, 7); F[bad] = np.nan
        sc = 10**(-.4 * (hd['MAGZP'] - 25.)); F = F * sc; n = n * sc
        lam = np.array(r['lam']); ra = np.array(r['ra']); de = np.array(r['dec']); x = np.linspace(0, len(lam) - 1, NL); rai = np.interp(x, np.arange(len(lam)), ra); dei = np.interp(x, np.arange(len(lam)), de)
        cd = np.cos(np.radians(de.mean())); tE = (ra[-1] - ra[0]) * cd; tN = de[-1] - de[0]; nrm = np.hypot(tE, tN); pE, pN = -tN / nrm, tE / nrm   # unit normal
        RA = rai[:, None] + PERP[None, :] * pE / 3600 / cd; DE = dei[:, None] + PERP[None, :] * pN / 3600
        px, py = w.all_world2pix(RA.ravel(), DE.ravel(), 0); v = map_coordinates(np.nan_to_num(F, nan=1e30), [py, px], order=1, mode='constant', cval=1e30).reshape(RA.shape); g = np.abs(v) < 1e20
        num += np.where(g, v, 0) / n**2; den += g / n**2; used.append(r['name']); per.append((r['mjd'], r['filt'], n, hd['MAGZP'], float(hd.get('SEEING', 0))))
        if len(used) % 20 == 0: print(len(used), 'images', flush=True)
SN = num / np.sqrt(np.maximum(den, 1e-30)); SN[den <= 0] = 0
lamf = np.interp(np.linspace(0, len(lam) - 1, NL), np.arange(len(lam)), lam)
np.savez(sys.argv[1], SN=SN, num=num, den=den, lam=lamf, perp=PERP, used=used, per=np.array([(p[0], p[2], p[3], p[4]) for p in per]), filt=[p[1] for p in per])
c = np.abs(PERP) <= 1.5; T = SN[:, c]; k = np.unravel_index(T.argmax(), T.shape); print('images used', len(used), 'by filter', {f: [p[1] for p in per].count(f) for f in set(p[1] for p in per)})
depth = 25 - 2.5 * np.log10(5 / np.sqrt(np.median(den[:, c]))); print('stack 5-sigma depth (flux scale of each filter, mixed)', round(depth, 2))
print('TARGET band |perp|<=1.5": max S/N', round(T.max(), 2), 'at lambda', round(lamf[k[0]], 3), 'perp', PERP[c][k[1]], 'mag there (all filters mixed)', round(25 - 2.5 * np.log10(max(num[:, c][k] / den[:, c][k], 1e-9)), 2))
rng = np.random.default_rng(7); cs = rng.uniform(15, 100, 200) * rng.choice([-1, 1], 200); ctl = np.array([SN[:, np.abs(PERP - c0) <= 1.5].max() for c0 in cs]); print('200 control bands: median', round(np.median(ctl), 2), 'max', round(ctl.max(), 2), 'number >= target', int((ctl >= T.max()).sum()))
ind = np.array([SN[:, np.abs(PERP - c0) <= 1.5].max() for c0 in np.r_[np.arange(-100, -14, 3.5), np.arange(15, 101, 3.5)]]); print('non-overlapping bands (', len(ind), '): median', round(np.median(ind), 2), 'max', round(ind.max(), 2), 'sorted top 5', np.sort(ind)[-5:].round(2))
print('whole map outside |perp|<10: max', round(SN[:, np.abs(PERP) > 10].max(), 2), ' rms', round(SN[:, np.abs(PERP) > 10].std(), 3))
wts = np.array([1 / p[2]**2 for p in per]); print('largest weight of one image', round(wts.max() / wts.sum(), 3), ' ratio smallest/median noise', round(min(p[2] for p in per) / np.median([p[2] for p in per]), 2))
