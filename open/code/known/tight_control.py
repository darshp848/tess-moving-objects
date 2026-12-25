"""Control of tight.py: GCT0044 (signal C69), orbit from its published places of 2014 to 2018 and the track, must give back 2026 WM7 on the last day of its 8-day arc in 2026. tight_control.py KNOWNDIR TRACKS.json DIR"""
import sys, re, glob; G = {}
for f in sorted(glob.glob(sys.argv[1] + '/gct/x/anc/*.psv')):
    for l in open(f):
        v = [x.strip() for x in l.split('|')]
        if 'GCT0044' in v[:3]: i = v.index('GCT0044'); w = v[i:]; k = next(j for j, x in enumerate(w) if re.match(r'\d{4}-\d\d-\d\dT', x)); G[w[k]] = dict(utc_mid=w[k], ra_deg=float(w[k + 1]), dec_deg=float(w[k + 2]), rms_ra=.1, stn=w[k - 1])
import json; json.dump(list(G.values()), open(sys.argv[3] + '/final_CTL.json', 'w'))
from tight import *
o = orbit_of('C69', 'CTL'); print(len(G), 'places', o['fit']); TL, UL, RL, NL, IL, EL = lists(); c, u = where(o, DAYS, A.earth(DAYS)); x, _ = off(c, u, c); sd = np.sqrt((x**2).sum(-1).mean(1)); i = np.clip(np.round(TL - DAYS[0] - .5).astype(int), 0, len(DAYS) - 2); s = np.linalg.norm(UL - (c[i] + c[i + 1]) / 2, axis=1) * AS
for k in np.flatnonzero(s < 4 * sd[i] + 60): print(NL[k], IL[k], mpcdate(TL[k]), 'off %.1f arcsec, our error %.1f' % (s[k], sd[i[k]]))
