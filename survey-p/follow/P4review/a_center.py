"""Reviewer check: where on each cached map (offset from map centre) is the P4 place? A peak always at (0,0) would point to a centre artifact."""
import pickle, json, glob, numpy as np
R = json.load(open('/home/user/tess-moving-objects/survey-p/follow/P4r2/chain.json')); G = R['ground']
out = []
for f in sorted(glob.glob('/home/user/fudata/nights/P4r2_0_0_*')) + sorted(glob.glob('/home/user/fudata/nights/P4_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if not isinstance(n, dict): print(f.split('/')[-1], 'TEXT', n); continue
    g = [q for q in G if abs(q['jd'] - n['jd']) < .3]
    row = dict(utc=n['utc'], ar=n['archive'], others=n['others'], nimg=len(n['images']), fwhm=n['fwhm'], depth5=n['depth5'], blank=n['blank'], predE=round(float(np.median(n['E'])), 1), predN=round(float(np.median(n['N'])), 1), ncand=len(n['cands']))
    z = n['z']; fin = np.isfinite(z); row['z_sd'] = round(float(np.nanstd(z)), 2); row['n_gt4'] = int((z[fin] > 4).sum()); row['n_lt-4'] = int((z[fin] < -4).sum())
    if g:
        g = g[0]; e = ((g['ra'] - n['ra'] + 180) % 360 - 180) * np.cos(np.radians(n['dec'])) * 3600; d = (g['dec'] - n['dec']) * 3600; row.update(E=round(e, 1), N=round(d, 1), sn=round(g['sn'], 2))
        i = int(round((e - n['X'][0, 0]) / n['step'])); j = int(round((d - n['Y'][0, 0]) / n['step'])); row['z_at'] = round(float(z[j, i]), 2)
        # nearest masked pixel (star mask or blank) and local usable share within 6 arcsec
        k = int(6 / n['step']); sub = fin[j - k:j + k + 1, i - k:i + k + 1]; row['usable6'] = round(float(sub.mean()), 2)
    out.append(row); print(row)
json.dump(out, open('a_center.json', 'w'), indent=0)
