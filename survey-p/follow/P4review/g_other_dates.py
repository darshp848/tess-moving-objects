"""Reviewer test with own downloads: is anything at the SKY places of the five DECam hits in single DECam images of OTHER dates (any CCD that covers the place)?
Raw images, nothing subtracted. A fixed star or galaxy of the hit's brightness would show at similar S/N on every date. Up to 6 other images per place, same filter first."""
import sys, json
from pathlib import Path
sys.path[:0] = ['/home/user/tess-moving-objects/survey-p']
from follow import *
import e_fit
fi.W = Path('/home/user/revdata'); (fi.W / 'cut').mkdir(exist_ok=True); (fi.W / 'gaia').mkdir(exist_ok=True)
OUT = Path('/home/user/tess-moving-objects/survey-p/follow/P4review/g_other_dates.json'); R = json.load(open(OUT)) if OUT.exists() else {}
for h in e_fit.D:
    ra, de = h['ra'], h['dec']; own = h.get('image', 'decam 1321786-S11-i'); k = own
    if k in R: continue
    exp0 = int(own.split()[1].split('-')[0]); filt = own[-1]; rows = []
    try: C = [n['name'] for n in fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=ra - .001, rahi=ra + .001, declo=de - .001, dechi=de + .001, layer='ls-dr11')).json()['polys'] if n['name'].startswith('decam') and n['name'][-1] in 'griz']
    except Exception as ex: R[k] = dict(note=repr(ex)[:150]); continue
    C = sorted(set(C)); oth = [c for c in C if abs(decam_date(int(c.split()[1].split('-')[0])) - decam_date(exp0)) > 1.5]; same = [c for c in C if c not in oth and c != own]
    oth.sort(key=lambda c: (c[-1] != filt, c[-1] not in 'ri', abs(int(c.split()[1].split('-')[0]) - exp0)))
    for c in same[:2] + oth[:6]:
        v = dict(archive='DECAM', layer='ls-dr11', ccd=c, image=c, jd=2400000.5 + decam_date(int(c.split()[1].split('-')[0]))); row = dict(image=c, rough_date=Time(v['jd'], format='jd').iso[:10], same_night=c in same)
        try:
            im = fi.Img(v, ra, de, 150.); g = np.arange(-1., 1.01, .25); E, N = np.meshgrid(g, g); f, e = im.on(ra, de, E, N); z = f / e
            row.update(fwhm=round(im.fwhm, 2), depth5_G=round(float(22 - 2.5 * np.log10(5 * e)), 2), sn_exact=None if not np.isfinite(z[4, 4]) else round(float(z[4, 4]), 1), sn_best_within_1=None if not np.isfinite(z).any() else round(float(np.nanmax(z)), 1), sn_a_fixed_source_of_the_hit_would_have=round(float(10 ** (-.4 * (h.get('G', 22.58) - 22)) / e), 1))
        except Exception as ex: row['note'] = repr(ex)[:120]
        rows.append(row); print(own, row, flush=True)
    R[k] = dict(place=[ra, de], hit_sn=h['sn'], ccds_at_place=len(C), images=rows); OUT.write_text(json.dumps(R, indent=0, default=float))
