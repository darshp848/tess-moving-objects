"""Do the linked control sources agree with JPL (seen from Cerro Tololo, W84)?"""
import sys, numpy as np
sys.path.insert(0, '/root/work/fu13/b/tools/b'); import archives as A
for n, L in (('2010 EU65', [(58616.22881, 226.53888, -29.48816), (58640.18524, 225.39450, -29.20519)]), ('2022 OU15', [(58635.37629, 292.02636, -36.90453), (58640.36930, 291.79615, -36.95246)])):
    J = A.jpl_radec('DES=' + n, [l[0] for l in L], 'W84')
    for l, j in zip(L, J): print(n, l[0], 'source minus JPL E %.2f N %.2f arcsec, V %.1f' % ((l[1] - j[0]) * np.cos(np.radians(l[2])) * 3600, (l[2] - j[1]) * 3600, j[4]))
