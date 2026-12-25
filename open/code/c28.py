"""C28: orbit through the S35 track, the S8 track (places of the best sum) and the DECam place; places in other DECam images."""
import json, os, sys, numpy as np, cloud, orbfit, years
from search import known
D = [json.loads(l) for l in open(os.environ['S'] + '/tess/p6.log') if l.startswith('{"best": 41.37')][0]; O8 = known.tess(8); s8 = [(t + 2457000 - 2400000.5 - 69.184 / 86400, r[0], r[1], 5., np.asarray(O8(t))) for t, r in zip(D['btjd'], D['radec'])]; C = cloud.Cloud('C28', n=5000, span=80); dec = [tuple(json.load(open(os.environ['OPEN_WORK'] + '/C28_obs.json'))[0])]
if __name__ == '__main__':
    f = orbfit.fit(C, s8); print('S35+S8 chi2 %.1f p %.3f' % (f['chi'], f['prob']), f['el'], f['res']); w = orbfit.where(f, [dec[0][0]], ['decam'], n=1500)[0]; print('DECam place from both TESS sectors: %.5f %.5f sigma %.1f x %.1f; measured minus predicted E %.1f N %.1f arcsec' % (*w[:4], (dec[0][1] - w[0]) * np.cos(np.radians(w[1])) * 3600, (dec[0][2] - w[1]) * 3600))
    P = json.load(open(os.environ['R'] + '/pred/C28_places.json')); print('ZTF places file:', type(P), str(P)[:300])
    g = orbfit.fit(C, s8 + dec, f['p']); print('all chi2 %.1f p %.3f' % (g['chi'], g['prob']), g['el'], g['res']); L = years.find(g, smax=4000.); json.dump(L, open(os.environ['OPEN_WORK'] + '/C28_years2.json', 'w'))
    for e in L: print(e['mjd'], e['filt'], e['exptime'], 'lim', e['depth5'], 'place', e['ra'], e['dec'], 'sigma', e['sig'], 'share', e['share'], e['image'][:20], [c[0] for c in e['chips']])
