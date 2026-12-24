"""Slow tracklets of the Isolated Tracklet File per CCD-sector. Field = circle of the same area as the CCD (radius 6.77 deg).
Slow: 5.0 to 16.5 arcsec/h, from tracklets whose rate is known to 1.5 arcsec/h or better (0.3 arcsec per position assumed)."""
import csv, numpy as np
from astropy.time import Time
Z = np.load('/home/user/itf/tracklets.npz'); rate = np.hypot(Z['vx'], Z['vy']) / 24
with np.errstate(all='ignore'): er = .3 * np.sqrt(12 / Z['n']) / (Z['span'] * 24)
base = (Z['rms'] < 1.5) & (Z['n'] >= 3) & (er < 1.5); slow = base & (rate > 5) & (rate < 16.5)
print('tracklets', len(rate), 'usable', base.sum(), 'slow', slow.sum()); mjd = Z['mjd']
v = np.deg2rad(Z['ra']), np.deg2rad(Z['dec']); U = np.c_[np.cos(v[1]) * np.cos(v[0]), np.cos(v[1]) * np.sin(v[0]), np.sin(v[1])]
o = np.argsort(mjd); M = mjd[o]; rows = []
for r in csv.DictReader(open('FIELDS_ALL.csv')):
    a, b = Time([r['date0'], r['date1']]).mjd; c = o[np.searchsorted(M, a):np.searchsorted(M, b + 1)]
    p, q = np.deg2rad(float(r['ra'])), np.deg2rad(float(r['dec'])); n = np.array([np.cos(q) * np.cos(p), np.cos(q) * np.sin(p), np.sin(q)])
    c = c[U[c] @ n > np.cos(np.deg2rad(6.77))]; s = c[slow[c]]
    rows.append((int(r['sector']), int(r['cam']), int(r['ccd']), float(r['ecl_lat']), len(c), len(s), int((Z['mag'][s] < 21.8).sum())))
R = np.array(rows); csv.writer(open('methods/itf_fields.csv', 'w')).writerows([('sector', 'cam', 'ccd', 'ecl_lat', 'tracklets', 'slow', 'slow_brighter_21.8')] + rows)
for n, k in (('all 416', R[:, 0] > 0), ('cam 1', R[:, 1] == 1), ('|lat|<15', abs(R[:, 3]) < 15), ('|lat|<30', abs(R[:, 3]) < 30), ('S19 cam1', (R[:, 0] == 19) & (R[:, 1] == 1))):
    x = R[k]; print(f'{n:10s} fields {k.sum():4d}  all: median {np.median(x[:,4]):.0f} mean {x[:,4].mean():.0f}   slow: median {np.median(x[:,5]):.0f} mean {x[:,5].mean():.1f}  with >=1 {np.mean(x[:,5]>0):.2f}   slow mag<21.8 mean {x[:,6].mean():.1f}')
from collections import Counter
print(Counter(Z['obs'][slow]).most_common(10))
