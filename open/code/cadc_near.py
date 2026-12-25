"""Images at CADC (CFHT, Subaru, Gemini and others) within DAYS of the sector whose footprint holds the middle of the cloud, or comes within 1 sigma. Lists only."""
import sys, json, io, csv, time, numpy as np, requests, cloud
from concurrent.futures import ThreadPoolExecutor
DAYS = 60
def q(s):
    for k in range(4):
        try:
            r = requests.post('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s), timeout=100, headers={'User-Agent': 'astro-research-client/1.0'})
            if r.status_code == 200: return list(csv.DictReader(io.StringIO(r.text)))
            e = r.text[:200]
        except Exception as x: e = repr(x)[:200]
        time.sleep(4 * k + 2)
    return [dict(error=e)]
def run(a):
    no, C = a; out = []
    for d in range(-DAYS, DAYS, 10):
        P = [C.places(C.mjd0 + t) for t in (d, d + 5, d + 10)]; ra = [np.median(np.unwrap(p[0], period=360)) % 360 for p in P]; de = [np.median(p[1]) for p in P]; c = np.cos(np.radians(de[1])); sg = max(np.std((p[0] - np.median(p[0]) + 180) % 360 - 180) * c for p in P) + max(np.std(p[1]) for p in P); half = max(np.hypot((ra[0] - ra[1]) * c, de[0] - de[1]), np.hypot((ra[2] - ra[1]) * c, de[2] - de[1]))
        for r in q(f"select o.collection, o.observationID, o.instrument_name, p.productID, p.energy_bandpassName, p.time_exposure, p.time_bounds_lower, p.dataRelease, o.target_name from caom2.Plane p join caom2.Observation o on o.obsID=p.obsID where o.collection in ('CFHT','SUBARU','SUBARUCADC','GEMINI','CFHTMEGAPIPE','NOAO','UKIRT','VISTA') and p.dataProductType='image' and p.time_bounds_lower between {C.mjd0+d} and {C.mjd0+d+10} and intersects(circle('ICRS',{ra[1]:.5f},{de[1]:.5f},{half+sg+.02:.4f}),p.position_bounds)=1"): r['day'] = d; out.append(r)
    return no, out
if __name__ == '__main__':
    L = [(no, cloud.Cloud(no, n=300)) for no in cloud.tracks()]
    with ThreadPoolExecutor(6) as p: R = dict(p.map(run, L))
    json.dump(R, open(sys.argv[1], 'w'), indent=0)
    for k, v in R.items():
        e = [x for x in v if 'error' in x]; g = {}
        for x in v:
            if 'error' not in x: g.setdefault((x['collection'], x['instrument_name'], x['energy_bandpassName'], x['time_exposure'][:5], x['time_bounds_lower'][:8]), []).append(x['productID'])
        if g or e: print(k, len(e), 'errors', e[:1], {str(a): b[:3] for a, b in list(g.items())[:12]})
