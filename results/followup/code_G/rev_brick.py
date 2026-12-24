"""Reviewer: Legacy Surveys DR10 tractor sources within 5 arcsec of each measured place, from the public brick files
(route used because the Data Lab TAP service gave no database connection). One download at a time; brick files are deleted after use.
Usage: rev_brick.py obs.json out.json tmpdir"""
import sys, json, re, os, time, math, numpy as np, requests
from astropy.io import fits
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from rev_list import get
obs = json.load(open(sys.argv[1])); out = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}; tmp = sys.argv[3]
for o, L in obs.items():
    for t, ra, de, s, nm in L:
        key = o + ' ' + nm
        if key in out: continue
        pg = get('https://www.legacysurvey.org/viewer/exposures/', ra='%.5f' % ra, dec='%.5f' % de, layer='ls-dr10').text
        m = re.search(r'Brick (\d{4}[pm]\d{3})', pg)
        if not m: print(key, 'no brick'); continue
        b = m.group(1); f = tmp + '/tractor-%s.fits' % b
        if not os.path.exists(f):
            r = get('https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/dr10/south/tractor/%s/tractor-%s.fits' % (b[:3], b)); open(f, 'wb').write(r.content)
        T = fits.open(f)[1].data; d = 3600 * np.hypot((T['ra'] - ra) * math.cos(math.radians(de)), T['dec'] - de); k = np.argsort(d)[:3]; R = []
        for i in k:
            row = dict(sep=round(float(d[i]), 2), type=str(T['type'][i]).strip(), ra=float(T['ra'][i]), dec=float(T['dec'][i]))
            for bd in 'griz':
                fl = float(T['flux_' + bd][i]); iv = float(T['flux_ivar_' + bd][i]); row['mag_' + bd] = round(22.5 - 2.5 * math.log10(fl), 2) if fl > 0 else None
                row['sn_' + bd] = round(fl * math.sqrt(iv), 1) if iv > 0 else None; row['nobs_' + bd] = int(T['nobs_' + bd][i])
            row['shape_r'] = round(float(T['shape_r'][i]), 2); R.append(row)
        n5 = int((d < 5).sum()); n1 = int((d < 1).sum())
        out[key] = dict(brick=b, n_within_1=n1, n_within_5=n5, nearest=R); json.dump(out, open(sys.argv[2], 'w'), indent=1)
        print(time.strftime('%H:%M:%S', time.gmtime()), key, 'brick', b, 'within 1": %d, within 5": %d' % (n1, n5), 'nearest:', R[0], flush=True)
for f in os.listdir(tmp): os.remove(tmp + '/' + f)
