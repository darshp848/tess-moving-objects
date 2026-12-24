"""Session F: places of worker E's ZTF orbit (last stage of s0007_*_ztf.json on survey-e) in the DECam exposures. epred.py JSON PEAK"""
import sys, json, pickle, numpy as np, fit as F, t8
from search import orbit, known
W = t8.W
def epred(js, exps):
    st = json.load(open(js))[-1]['fit']; x = np.array(st['barycentric_icrf_state']); jd0 = st['epoch_jd_tdb']; ob = [F.ground_obs(m, 0, 0) for _, m in exps]; f = F.Fit(ob, jd0); P = f.places(x[None], ob)[0]
    return [dict(exposure=n, mjd_mid=m, ra=float(a), dec=float(d)) for (n, m), (a, d) in zip(exps, P)], st
if __name__ == '__main__':
    S, P, rows = pickle.load(open(W + f'fam_{sys.argv[2]}.pkl', 'rb')); ex = sorted({(q['exposure'][:17], q['mjd_mid']) for q in rows}, key=lambda z: z[1]); ex.append(('c4d_160303_025255', 57450.11865)); ex.sort(key=lambda z: z[1])
    R, st = epred(sys.argv[1], ex); print({k: v[0] for k, v in st['elements'].items()})
    for r in R: print(r['exposure'], round(r['mjd_mid'], 5), 'RA %.5f Dec %.5f' % (r['ra'], r['dec']))
    json.dump(R, open(W + f'epred_{sys.argv[2]}.json', 'w'))
