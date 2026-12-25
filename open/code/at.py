"""Orbit through OBS and TESS: place in every image of look 1 and all sources (fixed ones too) of dec/NO.json within 3 sigma + 1.5 arcsec. at.py NO OBS.json"""
import sys, json, os, numpy as np, cloud, orbfit
no, of = sys.argv[1:3]; W = os.environ['OPEN_WORK']; O = [tuple(o) for o in json.load(open(of))]; C = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C, O); print(no, 'chi2 %.1f p %.3f' % (f['chi'], f['prob']), f['el']); J = json.load(open(f'{W}/dec/{no}.json')); E = {e['image'].split('/')[-1]: e for e in json.load(open(W + '/ccds.json'))[no]}
for e in J['exposures']:
    q = E[e['image']]; m = q['mjd'] + q['exptime'] / 172800; p = orbfit.where(f, [m], ['decam'])[0]; print('  ', e['image'][:22], e['filt'], 'day', e['day'], 'lim', q['depth5'], 'place %.5f %.5f sigma %.1fx%.1f' % p[:4], 'planted', e['recovered'].get('0.0'))
    L = []
    for s in e['sources']:
        dE, dN = (s['ra'] - p[0]) * np.cos(np.radians(p[1])) * 3600, (s['dec'] - p[1]) * 3600; r = np.hypot(dE, dN)
        if r < min(3 * p[2] + 1.5, 25): L.append((r, round(dE, 1), round(dN, 1), s['sn'], s['magpk'], s.get('width'), [v for _, v in s['other']]))
    for l in sorted(L)[:7]: print('        off %.1f"' % l[0], *l[1:])
