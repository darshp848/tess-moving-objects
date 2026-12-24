"""Palomar Transient Factory images (IRSA, 2009 to 2017) that hold the object. List only. python ptflist.py NAME ORBIT OUT"""
import sys, json, time, csv, io, requests, numpy as np, eph; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor; from catch_geo import inside
nm, f, out = sys.argv[1:4]; o = json.load(open(f)); F = eph.integrate(np.array(o['state']), o['epoch'], 2454800, 2457900); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), 'I41')[:2]]
def q(j):
    r, d = at(np.linspace(j, j + 10, 6)); r0, d0 = r[2:4].mean(), d[2:4].mean(); w = max(np.ptp(r) * np.cos(np.radians(d0)), np.ptp(d)) + .03; er = ''
    for k in range(7):
        try:
            z = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ptf/images/level1', params=dict(POS=f'{r0:.5f},{d0:.5f}', SIZE=f'{w:.4f}', where=f'obsjd>{j:.3f} and obsjd<{j+10:.3f}', columns='obsjd,fid,seeing,exptime,ccdid,pid,pfilename,ra1,dec1,ra2,dec2,ra3,dec3,ra4,dec4', ct='csv'), timeout=60)
            if z.ok and ('obsjd' in z.text[:300]): return list(csv.DictReader(io.StringIO(z.text)))
            er = str(z.status_code)
        except requests.RequestException as x: er = type(x).__name__
        time.sleep(2 + 2 * k)
    return 'ERR ' + er
J = np.arange(2454890., 2457780., 10.); K = {}; bad = 0
with ThreadPoolExecutor(3) as ex:
    for i, r in enumerate(ex.map(q, J)):
        if isinstance(r, str): bad += 1; r = []
        for v in r:
            j = float(v['obsjd']) + float(v['exptime']) / 2 / 86400; ra, de = at(j); e = inside(','.join(f"{v[f'ra{c}']}:{v[f'dec{c}']}" for c in (1, 2, 3, 4)), ra[0], de[0])
            if e > 10: K[v['pid']] = dict(jd_mid=j, utc=Time(j, format='jd').iso, fid=int(v['fid']), seeing=float(v['seeing'] or 0), exp=float(v['exptime']), pfile=v['pfilename'], ra=float(ra[0]), dec=float(de[0]), edge_arcsec=round(e, 1))
        if i % 40 == 0: print(time.strftime('%H:%M:%S', time.gmtime()), i, 'of', len(J), 'failed', bad, 'images', len(K), flush=True)
R = sorted(K.values(), key=lambda v: v['jd_mid']); json.dump(dict(object=nm, windows=len(J), failed=bad, images=R), open(out, 'w'), indent=0); N = {}; [N.setdefault((int(r['jd_mid'] - .2), r['fid']), []).append(r) for r in R]; print(nm, 'PTF images', len(R), 'nights', len(N), 'failed windows', bad, [(Time(k + .7, format='jd').iso[:10], 'gR??'[b - 1] if b < 3 else b, len(x)) for (k, b), x in sorted(N.items())])
