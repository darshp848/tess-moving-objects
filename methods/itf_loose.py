"""Same count with loose quality cuts and wider time windows."""
import csv, numpy as np
from astropy.time import Time
Z = np.load('/home/user/itf/tracklets.npz'); bright = ~(Z['mag'] > 21.8); rate = np.hypot(Z['vx'], Z['vy']) / 24; n, sp = Z['n'], Z['span'] * 24
with np.errstate(all='ignore'): er = .3 * np.sqrt(12 / n) / sp
S = dict(strict=(Z['rms'] < 1.5) & (n >= 3) & (er < 1.5) & (rate > 5) & (rate < 16.5), loose=(n >= 2) & (sp > .1) & (rate > 5 - 2 * er.clip(0, 2)) & (rate < 16.5 + 2 * er.clip(0, 2)))
v = np.deg2rad(Z['ra']), np.deg2rad(Z['dec']); U = np.c_[np.cos(v[1]) * np.cos(v[0]), np.cos(v[1]) * np.sin(v[0]), np.sin(v[1])]; F = list(csv.DictReader(open('FIELDS_ALL.csv')))
S = {k + ' and mag < 21.8 or none': v & bright for k, v in S.items()} | S
for name, s in S.items():
    i = np.where(s)[0]; i = i[np.argsort(Z['mjd'][i])]; M = Z['mjd'][i]
    for w in (0, 15, 30, 60):
        N = []
        for r in F:
            a, b = Time([r['date0'], r['date1']]).mjd; c = i[np.searchsorted(M, a - w):np.searchsorted(M, b + 1 + w)]
            p, q = np.deg2rad(float(r['ra'])), np.deg2rad(float(r['dec'])); N.append((U[c] @ [np.cos(q) * np.cos(p), np.cos(q) * np.sin(p), np.sin(q)] > np.cos(np.deg2rad(6.77))).sum())
        N = np.array(N); c1 = np.array([r['cam'] == '1' for r in F]); e = np.array([abs(float(r['ecl_lat'])) < 20 for r in F])
        print(f'{name} window +-{w} d: mean per field all {N.mean():.2f}, cam 1 {N[c1].mean():.2f}, |lat|<20 {N[e].mean():.2f}; fields with one or more: all {np.mean(N>0):.2f}, |lat|<20 {np.mean(N[e]>0):.2f}; max {N.max()}')
