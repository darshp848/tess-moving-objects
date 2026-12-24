"""p3_more.py obs.json MJD0 MJD1 out.json : exposures of all telescopes (CADC SSOIS) along the orbit fitted to obs.json, with predicted place and covariance (two-body, CTIO). No pixels."""
import p3_env, sys, json, csv, io, time, numpy as np, follow_pair as F, pix
from known_place import get
from astropy.time import Time
A = pix.A; TEL = ('DECam', 'MegaCam', 'HSC', 'OMEGACAM', 'Skymapper', 'VISTA', 'VST', 'Suprime')
def table(obs, a, b, k='p3'):
    p0, ch, el, g, C, r = get(k, obs); P, S = F.places(k, g, p0, C, [58668.]); X = S['helio'][0]; e = A.state_to_elements(X[:3], X[3:], S['jd'][0] - 2400000.5 - .0008); R = {}; fail = []
    d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
    for m in np.arange(a, b, 400.):
        q = dict(lang='en', search='orbel', epoch=f"{e['epoch'] + 2400000.5:.5f}", a=f"{e['a']:.7f}", e=f"{e['e']:.7f}", i=f"{e['i']:.6f}", longi=f"{e['node']:.6f}", peri=f"{e['peri']:.6f}", anom=f"{e['M']:.6f}", epoch1=d(m), epoch2=d(min(b, m + 400)), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
        try: s = A.get(A.SSOIS, q, timeout=120).text
        except Exception as x: fail.append((float(m), str(x)[:60])); time.sleep(5); continue
        if not s.startswith('Image'): fail.append((float(m), s[:80])); continue
        for x in csv.DictReader(io.StringIO(s), delimiter='\t'):
            if any(t in x['Telescope/Instrument'] for t in TEL): R.setdefault(x['Image'][:17], (float(x['MJD']), x['Filter'], float(x['Exptime'] or 0), x['Telescope/Instrument']))
        time.sleep(1)
    L = sorted(R.items(), key=lambda q: q[1][0]); out = []
    if L:
        P, S = F.places(k, g, p0, C, [q[1][0] for q in L])
        for (i, (m, f, t, T)), (ra, de) in zip(L, P):
            c = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * c, de - de[0]]) * 3600) + .04 * np.eye(2); w, v = np.linalg.eigh(V); out.append(dict(im=i, mjd=m, filt=f, exp=t, tel=T, ra=float(ra[0]), dec=float(de[0]), cov=V.tolist(), ax=[float(np.sqrt(w[1])), float(np.sqrt(w[0]))], pa=float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180)))
    return out, fail, dict(chi2=ch, el=el)
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); T, fail, fit = table(obs, float(sys.argv[2]), float(sys.argv[3])); print('fit', fit, 'no answer for', fail)
    for r in T: print(r['tel'][:14], r['im'], '%.5f' % r['mjd'], r['filt'], r['exp'], 'RA %.5f Dec %.5f' % (r['ra'], r['dec']), '1-sigma %.1f x %.1f arcsec PA %.0f' % (*r['ax'], r['pa']), flush=True)
    json.dump(dict(fit=fit, no_answer=fail, images=T), open(sys.argv[4], 'w'))
