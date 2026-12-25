"""CFHT MegaCam images of the CADC list: which share of the cloud is on them, and cutouts (caom2ops CIRCLE)."""
import sys, os, json, numpy as np, requests, cloud, concurrent.futures as cf
S = os.environ['S']; J = json.load(open(S + '/work/cadc.json'))
def one(a):
    no, k, ra, de, rad = a; f = f'{S}/ztf/cfht/{no}_{k}.fits'
    if os.path.exists(f): return k, 'have'
    for t in range(6):
        try:
            r = requests.get(f'https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}.fits.fz&CIRCLE={ra:.5f}%20{de:.5f}%20{rad:.4f}', headers={'User-Agent': 'astro-research-client/1.0'}, timeout=(5, 100))
            if r.ok: open(f, 'wb').write(r.content); return k, len(r.content)
            e = str(r.status_code) + r.text[:80]
        except Exception as x: e = type(x).__name__
    return k, e
if __name__ == '__main__':
    jobs = []
    for no in sys.argv[1:]:
        C = cloud.Cloud(no, n=3000); rows = {r['productID']: r for r in J[no] if r.get('instrument_name') == 'MegaPrime' and r['productID'].endswith('p')}
        for k, r in sorted(rows.items()):
            t = float(r['time_bounds_lower']) + float(r['time_exposure']) / 172800; ra, de = C.places(t, 'cfht'); a, d = np.median(ra), np.median(de); x, y = (ra - a) * np.cos(np.radians(d)) * 3600, (de - d) * 3600; w = np.sqrt(np.linalg.eigvalsh(np.cov(np.c_[x, y].T)))
            print(no, k, r['energy_bandpassName'], r['time_exposure'], 'mjd %.4f day %.1f' % (t, t - C.mjd0), 'place %.4f %.4f' % (a, d), 'cloud 1s %.0f x %.0f' % (w[1], w[0]), '99.5%% radius %.0f' % np.percentile(np.hypot(x, y), 99.5), r['dataRelease'][:10], flush=True)
            jobs.append((no, k, a, d, min(np.percentile(np.hypot(x, y), 99.5) / 3600 + .01, .3)))
    with cf.ThreadPoolExecutor(4) as ex:
        for q in ex.map(one, jobs): print(*q, flush=True)
