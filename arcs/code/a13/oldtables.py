"""Chips of the DR6 and DR9 tables of the Legacy Surveys that hold the predicted place of A13 (the DR10 and DR11 tables were tested by the lead session)."""
import sys, os, csv, numpy as np; from astropy.io import fits; from astropy.time import Time
P = list(csv.DictReader(open('/home/user/tess-moving-objects/arcs/work/A13_path.csv'))); m = Time([p['utc'] for p in P]).mjd; ra0 = [float(p['ra']) for p in P]; de0 = [float(p['dec']) for p in P]
for f in sys.argv[1:]:
    t = fits.open(f)[1].data; c = [x.lower() for x in t.names]; g = lambda k: t[k]
    mj = g('mjd_obs').astype(float); r, d = np.interp(mj, m, ra0), np.interp(mj, m, de0); k = np.where((abs(g('ra')-r)*np.cos(np.radians(d)) < .5) & (abs(g('dec')-d) < .5))[0]
    print(os.path.basename(f), len(t), 'mjd', mj[mj > 1000].min(), mj.max(), 'near', len(k))
    for i in k:
        q = t[i]; dx = (r[i]-q['crval1'])*np.cos(np.radians(d[i])); dy = d[i]-q['crval2']; M = np.array([[q['cd1_1'], q['cd1_2']], [q['cd2_1'], q['cd2_2']]], float); x, y = np.linalg.solve(M, [dx, dy])+[q['crpix1'], q['crpix2']]
        if -60 < x < q['width']+60 and -60 < y < q['height']+60: print('  ', Time(mj[i], format='mjd').isot[:19], str(q['image_filename'])[-45:], q['expnum'], q['ccdname'], q['filter'], 'exp', q['exptime'], 'fwhm px', round(float(q['fwhm']), 2), 'xy %.0f %.0f' % (x, y), {n: q[n] for n in t.names if n in ('ccd_cuts', 'ccdnmatch', 'ccdzpt', 'photometric', 'blacklist_ok')})
