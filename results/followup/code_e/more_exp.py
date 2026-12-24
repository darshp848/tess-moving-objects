"""more_exp.py PEAK obs.json MJD0 MJD1 : every telescope's exposures (CADC SSOIS) on the fitted orbit, with predicted place, errors, and whether the viewer has the CCD."""
import sys, json, csv, io, numpy as np, follow_pair as F, link_ground as l, pix
from known_place import get
import archives as A
from astropy.time import Time
def table(k, obs, a, b, tel=('DECam', 'MegaCam', 'HSC', 'OMEGACAM', 'Skymapper')):
    import nbody; f_ = nbody.nfit(k, obs); P, S = nbody.where(f_, [58668.]); el, ch, p0, C = f_['el'], f_['chi'], f_['p'], f_['C']; X = S['helio'][0]; e = A.state_to_elements(X[:3], X[3:], S['jd'][0] - 2400000.5 - .0008); R = {}
    for m in np.arange(a, b, 400.):
        d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d'); q = dict(lang='en', search='orbel', epoch=f"{e['epoch'] + 2400000.5:.5f}", a=f"{e['a']:.7f}", e=f"{e['e']:.7f}", i=f"{e['i']:.6f}", longi=f"{e['node']:.6f}", peri=f"{e['peri']:.6f}", anom=f"{e['M']:.6f}", epoch1=d(m), epoch2=d(min(b, m + 400)), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv'); s = A.get(A.SSOIS, q, timeout=90).text
        if not s.startswith('Image'): print('SSOIS', s[:100]); continue
        for x in csv.DictReader(io.StringIO(s), delimiter='\t'):
            if any(t in x['Telescope/Instrument'] for t in tel): R.setdefault(x['Image'][:17], (float(x['MJD']), x['Filter'], float(x['Exptime'] or 0), x['Telescope/Instrument']))
    L = sorted(R.items(), key=lambda q: q[1][0]); P, S = nbody.where(f_, [q[1][0] for q in L]); out = []
    for (i, (m, f, t, T)), (ra, de) in zip(L, P):
        c = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * c, de - de[0]]) * 3600) + .01 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(V)); out.append(dict(im=i, mjd=m, filt=f, exp=t, tel=T, ra=float(ra[0]), dec=float(de[0]), cov=V.tolist(), ax=[float(w[1]), float(w[0])]))
    return out, (p0, ch, el, C)
if __name__ == '__main__':
    obs = json.load(open(sys.argv[2])); T, f = table(sys.argv[1], obs, float(sys.argv[3]), float(sys.argv[4])); used = {o[4][:6] for o in obs}
    for r in T:
        v = ''
        if 'DECam' in r['tel'] and r['ax'][0] < 150:
            q = pix.lst(r['ra'], r['dec']); t = A.decam_sec(r['im']); v = [(y, c) for i, (y, c, b) in q.items() if A.decam_sec(i)[0] == t[0] and abs(A.decam_sec(i)[1] - t[1]) < 5]
        r['view'] = v; print(r['tel'][:14], r['im'], '%.4f' % r['mjd'], r['filt'], r['exp'], 'RA %.5f Dec %.5f' % (r['ra'], r['dec']), 'err %.1f x %.1f' % tuple(r['ax']), v, flush=True)
    json.dump(T, open(f'/root/work/fu13/more_{sys.argv[1]}.json', 'w'))
