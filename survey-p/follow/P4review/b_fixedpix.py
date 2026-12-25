"""Reviewer check: the five 2023 peaks sit at nearly the same map offset (E -22, N -13). Is there a fixed pattern at that map pixel on maps where P4 is elsewhere?
Also: does the final orbit predict that near-constant offset smoothly (dense dates)?"""
import pickle, glob, numpy as np
for f in sorted(glob.glob('/home/user/fudata/nights/P4r2_0_0_*')) + sorted(glob.glob('/home/user/fudata/nights/P4_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if not isinstance(n, dict): continue
    z = n['z']; s = n['step']; o = []
    for E, N in ((-22.4, -13.4), (17.8, 8.0), (2.5, 1.0)):
        i = int(round((E + 400) / s)); j = int(round((N + 400) / s)); k = int(round(1.5 / s)); o.append(round(float(np.nanmax(z[j - k:j + k + 1, i - k:i + k + 1])), 1))
    print(n['utc'], n['archive'], 'max z within 1.5 arcsec of map offsets (-22.4,-13.4), (17.8,8.0), (2.5,1.0):', o)
