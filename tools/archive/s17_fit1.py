import json, pickle, sys, numpy as np, eph, fit, hunt, places
from astropy.time import Time
o = json.load(open(eph.ROOT + '/results/archive/s17_orbit0.json')); iC = np.linalg.inv(np.array(o['cov'])); T = {'c4d_181013_032906': '2018-10-13 03:30:02', 'c4d_181015_015027': '2018-10-15 01:52:32', 'c4d_180902_061924': '2018-09-02 06:20:04'}
obs = []
for k, t in T.items():
    d = pickle.load(open(f'{hunt.ls1.SP}/s1_{k}.pkl', 'rb'))
    for x in d['inside']: obs.append(dict(jd=Time(t).jd, ra=x['ra'], dec=x['dec'], se=.1, sn=.1, site='W84', tag=k, snr=x['sn'], mag=x['mag'], w=x['w']))
from itertools import combinations
for m in (3,):
    for c in combinations(obs, m):
        if len({q['tag'] for q in c}) < m: continue
        S, C, c2, r = fit.fit(o['state'], o['epoch'], list(c), prior=(np.array(o['state']), iC)); print([(q['tag'], round(q['snr'], 1)) for q in c], 'chi2', round(c2, 2), 'prior', round(float((S - o['state']) @ iC @ (S - o['state'])), 2), np.round(r, 2).tolist())
        if c2 < 9: best = (S, C, c)
S, C, c = best; json.dump(dict(state=S.tolist(), cov=C.tolist(), epoch=o['epoch'], source='stage 1: ZTF arc 2019 (prior) + DECam 2018-09-02, 10-13, 10-15; preliminary positions from the image WCS, 0.1 arcsec', obs=list(c)), open(eph.ROOT + '/results/archive/s17_orbit1.json', 'w'), indent=0)
e = eph.elements(S, o['epoch']); print({k: round(float(v), 4) for k, v in e.items()}); q = fit.draw(S, C, 500); E = [eph.elements(x, o['epoch']) for x in q]; print({k: round(float(np.std([x[k] for x in E])), 4) for k in e})
