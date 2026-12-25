"""Images at CADC whose footprint holds the place of a fitted orbit, all years. Lists only. cadc_orbit.py OBS.json SIGNAL OUT.json FROM TO"""
import sys, json, numpy as np, cloud, orbfit; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor; from cadc_near import q
obs = [tuple([*o[:4], np.array(o[4]) if isinstance(o[4], list) else o[4]]) for o in json.load(open(sys.argv[1]))]; C = cloud.Cloud(sys.argv[2], n=4000, span=80); f = orbfit.fit(C, obs); print('chi2 %.1f chance %.3f' % (f['chi'], f['prob']), f['el'], f['res'], flush=True)
G = np.arange(Time(sys.argv[4]).mjd, Time(sys.argv[5]).mjd, 10.); P = orbfit.where(f, list(G + 5), [None] * len(G), n=300); E = orbfit.where(f, list(np.r_[G, G[-1] + 10]), [None] * (len(G) + 1), n=4)
def one(i):
    ra, de = P[i][:2]; r = np.hypot((E[i + 1][0] - E[i][0]) * np.cos(np.radians(de)), E[i + 1][1] - E[i][1]) / 2 + P[i][2] / 3600 + .01
    return q(f"select o.collection, o.observationID, o.instrument_name, p.productID, p.energy_bandpassName, p.time_exposure, p.time_bounds_lower, p.time_bounds_upper, p.dataRelease, p.position_bounds, o.target_name from caom2.Plane p join caom2.Observation o on o.obsID=p.obsID where o.collection in ('CFHT','CFHTMEGAPIPE','SUBARU','SUBARUCADC','GEMINI','DAO','NEOSSAT') and p.dataProductType='image' and p.time_bounds_lower between {G[i]:.1f} and {G[i] + 10:.1f} and INTERSECTS(CIRCLE('ICRS',{ra:.5f},{de:.5f},{r:.4f}), p.position_bounds)=1")
with ThreadPoolExecutor(5) as ex: R = [x for v in ex.map(one, range(len(G))) for x in v]
json.dump(R, open(sys.argv[3], 'w'), indent=0); print(len(R), 'rows', sum('error' in x for x in R), 'errors', [x for x in R if 'error' in x][:1]); S = {}
for x in R:
    if 'error' in x: continue
    m = (float(x['time_bounds_lower']) + float(x['time_bounds_upper'] or x['time_bounds_lower'])) / 2; S.setdefault((x['collection'], x['instrument_name'], x['energy_bandpassName'], round(m, 3)), (x['observationID'], x['time_exposure'], x['dataRelease'][:10], x['target_name'], x['position_bounds'][:0]))
ks = sorted(S, key=lambda k: k[3]); W = orbfit.where(f, [k[3] for k in ks], [None] * len(ks), n=300) if ks else []
for k, w in zip(ks, W): print(Time(k[3], format='mjd').iso[:16], k[:3], S[k], '%.4f %.4f' % w[:2], 'sigma %.0f x %.0f' % w[2:4])
