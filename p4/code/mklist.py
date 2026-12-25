"""Search regions for the blind second measurement: the seven P4 images, each with one region that holds the old place at a random spot and two control regions
on the same image, 40 to 120 arcsec away, without a Pan-STARRS source within 6 arcsec or a Gaia star within 8 (the same is true at the P4 places).
Writes second/list.json (names, centers, no hint) and the key to the folder outside the repository; prints the key's SHA-256."""
import os, sys, time, json, csv, io, hashlib, secrets, numpy as np, requests, core
from astropy.time import Time
S = os.environ['S']; W = S + '/wt/survey-p/survey-p/follow/P4r3/'; O = json.load(open(W + 'orbit.json')); X = np.array(O['state_barycentric_icrf_au_auperday'])
def place(jd, stn='W84'): D = core.look(X, O['epoch_jd_tdb'], core.utc2tdb(np.atleast_1d(jd)), core.ground(np.atleast_1d(jd), stn), core.P, core.MASS)[0]; D /= np.linalg.norm(D); return float(np.degrees(np.arctan2(D[1], D[0])) % 360), float(np.degrees(np.arcsin(D[2])))
L = [('decam-488158-N1', 'z', '2015-10-29T00:53:18'), ('decam-660462-N26', 'r', '2017-07-21T05:42:20'), ('decam-660463-N26', 'g', '2017-07-21T05:44:39'), ('decam-661964-N27', 'r', '2017-07-25T06:49:34'), ('decam-669945-S28', 'r', '2017-08-21T04:20:02'), ('decam-670328-N27', 'r', '2017-08-22T04:01:55'), ('decam-1321786-S11', 'i', '2024-08-26T06:28:56')]
def rows(t): return np.array([[float(v) for v in x[:2]] for x in list(csv.reader(io.StringIO(t)))[1:]]).reshape(-1, 2)
def ask(f):
    for k in range(5):
        try: r = f(); r.raise_for_status(); return rows(r.text)
        except requests.RequestException as x: print('   again', repr(x)[:80]); time.sleep(4 * (k + 1))
    raise SystemExit('catalogue does not answer')
UA = {'User-Agent': 'astro-research-client/1.0'}
def ps1(ra, de): return ask(lambda: requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': de, 'radius': .045, 'nDetections.gte': 2, 'columns': '[raMean,decMean]', 'pagesize': 5000}, headers=UA, timeout=60))
def gaia(ra, de): return ask(lambda: requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=f"SELECT ra,dec FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{de:.5f},0.045))"), headers=UA, timeout=60))
if __name__ == '__main__':
    g = np.random.default_rng(secrets.randbits(64)); out = []; key = []; pred = {}
    for n, b, t in L:
        ra, de = place(Time(t).jd); pred[n] = dict(band=b, utc=t, ra=round(ra, 6), dec=round(de, 6)); c = np.cos(np.radians(de)); cat = dict(ps1=ps1(ra, de), gaia=gaia(ra, de))
        far = lambda q: [float(np.hypot((v[:, 0] - q[0]) * c, v[:, 1] - q[1]).min() * 3600) for v in cat.values()]; print(n, 'catalogue rows', [len(v) for v in cat.values()], 'nearest to the place', [round(v, 1) for v in far((ra, de))])
        sp = []
        while len(sp) < 2:
            r, a = np.sqrt(g.uniform(40**2, 120**2)), g.uniform(0, 2 * np.pi); q = (ra + r * np.cos(a) / 3600 / c, de + r * np.sin(a) / 3600); f = far(q)
            if f[0] > 6 and f[1] > 8 and all(np.hypot((q[0] - z[0]) * c, q[1] - z[1]) * 3600 > 25 for z in sp): sp.append(q)
        for k, q in enumerate([(ra, de)] + sp):
            r, a = 6 * np.sqrt(g.uniform()), g.uniform(0, 2 * np.pi); e = dict(kind='viewer', name=n, chip=n.split('-')[2], band=b, ra=round(q[0] + r * np.cos(a) / 3600 / c, 5), dec=round(q[1] + r * np.sin(a) / 3600, 5)); out.append((g.uniform(), e, 'P4' if k == 0 else 'control', q))
    out.sort(key=lambda x: x[0]); F = [dict(id='R%02d' % (i + 1), **e) for i, (_, e, _, _) in enumerate(out)]; key = {'R%02d' % (i + 1): dict(what=w, ra=q[0], dec=q[1]) for i, (_, _, w, q) in enumerate(out)}
    H = os.path.dirname(os.path.abspath(__file__)); json.dump(F, open(H + '/../second/list.json', 'w'), indent=1); k = json.dumps(dict(salt=secrets.token_hex(16), key=key), indent=1); open(S + '/key.json', 'w').write(k); print('SHA-256 of key.json', hashlib.sha256(k.encode()).hexdigest(), len(F)); json.dump(pred, open(S + '/pred1.json', 'w'), indent=1); print(json.dumps(pred))
