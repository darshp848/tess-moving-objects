"""Worker N: turns the CADC list into results/part-c/images_n.csv (one row per image, place and 1-sigma error from orbit_own.py) and prints one row per night for the deep cameras.
usage: python images_n.py EPH.npy SSOIS.csv OUT.csv"""
import csv, sys, collections, numpy as np
from datetime import datetime, timedelta
T = np.load(sys.argv[1]); R = list(csv.DictReader(open(sys.argv[2]))); D = lambda m: (datetime(1858, 11, 17) + timedelta(days=m)).strftime('%Y-%m-%dT%H:%M:%S'); out = []
def deg(r):
    if ':' not in r['Object_RA']: return float(r['Object_RA']), float(r['Object_Dec'])
    h = [float(q) for q in r['Object_RA'].split(':')]; q = [abs(float(z)) for z in r['Object_Dec'].split(':')]; return 15 * (h[0] + h[1] / 60 + h[2] / 3600), (-1 if r['Object_Dec'].strip().startswith('-') else 1) * (q[0] + q[1] / 60 + q[2] / 3600)
for r in R:
    m = float(r['MJD']); ra, de, e1, e2 = (float(np.interp(m + 2400000.5, T[:, 0], T[:, i])) for i in (1, 2, 3, 4)); a, d = deg(r)
    if np.hypot((a - ra) * np.cos(np.radians(de)), d - de) * 3600 > 60: continue              # a few rows of the list carry another place
    out.append([r['Telescope/Instrument'], D(m), round(m, 5), r['Filter'], r['Exptime'], f'{ra:.5f}', f'{de:.5f}', round(e1, 1), round(e2, 1), r['Image']])
out.sort(key=lambda o: (o[0], o[2])); w = csv.writer(open(sys.argv[3], 'w')); w.writerow('camera utc_listed mjd filter seconds ra dec err_ra err_dec image'.split()); w.writerows(out); print(len(out), 'of', len(R), 'rows kept')
N = collections.defaultdict(list)
for o in out:
    if any(k in o[0] for k in ('DECam', 'MegaCam', 'HSC', 'OMEGACAM')) and float(o[4] or 0) >= 30: N[o[0], int(o[2] - .15)].append(o)
for (c, n), v in sorted(N.items(), key=lambda q: q[0][1]):
    F = collections.Counter((o[3].split('.')[0][:6].strip().split(' ')[0], int(float(o[4]))) for o in v); print(f"| {v[0][1][:16]} | {c.split('/')[1]} | " + ', '.join(f'{k} x {f} {s} s' for (f, s), k in F.most_common(5)) + f' | {v[0][5]} | {v[0][6]} | {v[0][7]:.0f}" x {v[0][8]:.0f}" | {v[0][9][:40]} |')
