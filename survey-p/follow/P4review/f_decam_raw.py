"""Reviewer test with own downloads (Legacy Surveys viewer, single DECam CCD images; cache in /home/user/revdata, deleted afterwards):
star-shaped light in the RAW single images (no other night subtracted) at the place the DECam-only orbit predicts, in every old DECam image of the list,
and at the same SKY places in the images of the other dates (a fixed source would be there on both dates; a moving body only on its own)."""
import sys, json
from pathlib import Path
sys.path[:0] = ['/home/user/tess-moving-objects/survey-p']
from follow import *
import e_fit
fi.W = Path('/home/user/revdata'); (fi.W / 'cut').mkdir(exist_ok=True); (fi.W / 'gaia').mkdir(exist_ok=True)
o = e_fit.fit(e_fit.D); print('DECam-only orbit', o['el'], 'chi2', round(o['chi2'], 2), flush=True)
L = json.load(open(out('P4r3') / 'places.json'))['places'] + json.load(open(out('P4r3') / 'places_b.json'))['places']; seen = set(); V = []
for v in L:
    if v['image'] in seen or v['image'][-1] == 'g': continue
    seen.add(v['image']); V.append(v)
g4 = [g for g in e_fit.D if g['jd'] > 2460000][0]; V.append(dict(archive='DECAM', layer='ls-dr11', ccd='decam 1321786-S11-i', image='decam 1321786-S11-i', jd=g4['jd'], ra=g4['ra'], dec=g4['dec'], utc='2024-08-26'))
R = []; I = {}
for v in V:
    ra, de = v['ra'], v['dec']
    for _ in range(2):
        m = e_fit.miss(o, [dict(archive='DECAM', jd=v['jd'], ra=ra, dec=de, sig=1.)])[0]; ra, de = fi.off(ra, de, m[0], m[1]); ra, de = float(ra), float(de)
    row = dict(image=v['image'], utc=str(v.get('utc')), ra=round(ra, 6), dec=round(de, 6), used_in_fit=any(abs(g['jd'] - v['jd']) < 1e-4 for g in e_fit.D))
    try:
        im = fi.Img(v, ra, de, 200.); I[v['image']] = (im, ra, de); g = np.arange(-1.5, 1.51, .25); E, N = np.meshgrid(g, g); f, e = im.on(ra, de, E, N); z = f / e; c = len(g) // 2; k = np.unravel_index(np.nanargmax(z), z.shape) if np.isfinite(z).any() else None
        row.update(fwhm=round(im.fwhm, 2), depth5_G=round(float(22 - 2.5 * np.log10(5 * e)), 2), sn_exact=None if not np.isfinite(z[c, c]) else round(float(z[c, c]), 1), sn_best_within_1p5=None if k is None else round(float(z[k]), 1), best_offset_EN=None if k is None else [round(float(E[k]), 2), round(float(N[k]), 2)], G=None if k is None or f[k] <= 0 else round(float(22 - 2.5 * np.log10(f[k])), 2))
        # same reading at 3000 random places of the same image: scatter and share as high
        rg = np.random.default_rng(1); a, b = rg.uniform(-170, 170, (2, 3000)); fr, _ = im.on(ra, de, a, b); zr = fr / e; zr = zr[np.isfinite(zr)]; row.update(random_places=len(zr), random_scatter=round(float(1.4826 * np.median(abs(zr - np.median(zr)))), 2), random_share_as_high_as_exact=None if row['sn_exact'] is None else round(float((zr >= z[c, c]).mean()), 4))
    except Exception as ex: row['note'] = repr(ex)[:150]
    R.append(row); print(row, flush=True)
X = []
for a, (im, ra, de) in I.items():
    for b, (_, r2, d2) in I.items():
        if a == b: continue
        E = np.array([[wrap(r2 - ra) * np.cos(np.radians(de)) * 3600]]); N = np.array([[(d2 - de) * 3600]])
        if max(abs(E[0, 0]), abs(N[0, 0])) > 195: continue
        g = np.arange(-1., 1.01, .25); EE, NN = np.meshgrid(E[0, 0] + g, N[0, 0] + g); f, e = im.on(ra, de, EE, NN); z = f / e
        X.append(dict(image=a, sky_place_of=b, sn_best_within_1=None if not np.isfinite(z).any() else round(float(np.nanmax(z)), 1), sn_exact=None if not np.isfinite(z[4, 4]) else round(float(z[4, 4]), 1))); print(X[-1], flush=True)
json.dump(dict(orbit=o['el'], own_place=R, other_dates_same_sky=X), open('/home/user/tess-moving-objects/survey-p/follow/P4review/f_decam_raw.json', 'w'), indent=0, default=float)
