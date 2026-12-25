"""Adds a blind TESS peak of another sector (three places of 20, 12 and 20 arcsec at -8, 0 and +8 days) to the places of a signal. add_peak.py SIGNAL OBS.json KNOWN.csv FIELD X OUT.json"""
import sys, csv, json, numpy as np, cloud, orbfit
from search import known
no, of, cf, fl, xx, out = sys.argv[1:7]; w = next(r for r in csv.DictReader(open(cf)) if r['field'] == fl and r['x'] == xx); o = json.load(open(of)); t0 = float(w['btjd']); O = known.tess(int(fl[1:5])); v = float(w['speed_px_day']) * 21 / 3600; pa = np.radians(float(w['pa_deg'])); ra, de = float(w['ra']), float(w['dec'])
for d, s in ((-8, 20.), (0, 12.), (8, 20.)):
    p = np.asarray(O(t0 + d)); o.append([t0 + d + 2457000 - 2400000.5 - 69.184 / 86400, ra + v * d * np.sin(pa) / np.cos(np.radians(de)), de + v * d * np.cos(pa), s, p.ravel().tolist()])
json.dump(o, open(out, 'w')); C = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C, [tuple([*q[:4], np.array(q[4]) if isinstance(q[4], list) else q[4]]) for q in o]); print(no, 'chi2 %.1f chance %.3f' % (f['chi'], f['prob']), f['el'], f['res'][-3:], f['res'][:-3])
