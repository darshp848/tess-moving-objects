# the star-like source just outside the region in image B: which orbits come nearest, and where would they be in image A
from region import *
D, P, el = cloud(track(), 40000, seed=9, pos=10., rate=1.0); mB, mA = (Time(IM[k][1]).mjd for k in ('181019z', '180922z'))
s = sky(D, P, [mA, mB], 'decam'); d = np.hypot((s[:, 1, 0] - 21.05929) * 3600, (s[:, 1, 1] - .26592) * 3600); i = d < 4
L = track()['line']; print('orbits (errors doubled) within 4 arcsec:', i.sum(), 'of', len(P), 'nearest', d.min().round(1)); 
Dl = link.Data([track()])
if i.sum():
    ch = np.array([(lambda r: r @ r)(Dl.res(p)[:-2]) for p in P[i]]); a = (s[i, 0] - [23.73573, .79631]) * 3600; print('chi2 of the TESS line (4 numbers), written errors: min', ch.min().round(1), 'median', np.median(ch).round(1)); j = np.argsort(ch)[:200]; print('place in A, E N', np.percentile(a[j], [5, 50, 95], 0).round(0).tolist(), 'distance au', np.percentile(el[i][j, 0], [5, 50, 95]).round(1), 'e', np.percentile(el[i][j, 3], [5, 50, 95]).round(2), 'i', np.percentile(el[i][j, 4], [5, 50, 95]).round(0))
