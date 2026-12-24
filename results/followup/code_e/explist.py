"""Exposures near the TESS date that may hold a peak: CADC SSOIS, all telescopes, for 7 orbits spread over the cloud. explist.py DAYS"""
import sys, json, csv, io, numpy as np, cloud as c
sys.path.insert(0, '/root/work/fu13/b/tools/b'); import archives as A
from astropy.time import Time; from search import known, orbit
days = float(sys.argv[1]); out = {}
from explist_ctl import CTL
def rows(el, a, b):
    d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
    p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(a), epoch2=d(b + 1), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    s = A.get(A.SSOIS, p, timeout=90).text
    if not s.startswith('Image'): raise RuntimeError('SSOIS: ' + s[:200])
    return list(csv.DictReader(io.StringIO(s), delimiter='\t'))
for k, (n, x, s) in {**c.PEAKS, **CTL}.items():
    t, h = c.track(n, x); S = c.cloud(s, t, n=2000); m = S['t0'] + 56999.5; X = S['helio']; a = S['el']['a']; ok = np.where((a > 0) & (S['el']['e'] < .97))[0]
    pl = c.places(S, [m + 2400000.5 + days])[0]; o = ok[np.argsort(pl[0][ok])]; pick = o[np.linspace(.03 * len(o), .97 * len(o) - 1, 5).astype(int)]; R = {}
    for j in pick:
        el = A.state_to_elements(X[j, :3], X[j, 3:], S['jd'][j] - 2400000.5 - 0.0008)
        try:
            for r in rows(el, m - days, m + days): R.setdefault((r['Telescope/Instrument'], r['Image']), dict(tel=r['Telescope/Instrument'], image=r['Image'].split()[0], mjd=float(r['MJD']), filt=r['Filter'], exptime=float(r['Exptime'] or 0), ra=float(r['Object_RA']), dec=float(r['Object_Dec']), n=0))['n'] += 1
        except Exception as e: print(k, 'failed', str(e)[:150], flush=True)
    L = sorted(R.values(), key=lambda r: r['mjd']); out[k] = L; T = {}
    for r in L: T[r['tel']] = T.get(r['tel'], 0) + 1
    print(k, h['id'], T, flush=True)
    for r in L:
        if 'ZTF' not in r['tel'] and 'WISE' not in r['tel']: print('   ', r['tel'], r['image'], '%.4f (%+.1f d)' % (r['mjd'], r['mjd'] - m), r['filt'], r['exptime'], 'orbits', r['n'], flush=True)
    json.dump(out, open('/root/work/fu13/exp.json', 'w'))
