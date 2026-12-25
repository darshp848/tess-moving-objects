"""Other nights for every region: viewer chips (g, r, i, 2013 or later), Pan-STARRS DR2, Legacy DR10. One S/N map per chip and region, read at each source. Writes others3_<group>.json"""
import sys, os, json, re, io, csv, time, warnings
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from astropy.io import fits
import measure3 as M; import fetch
B = os.path.dirname(os.path.abspath(__file__)); M.S = B; G = sys.argv[2]
def get(u, **k):
    for t in range(6):
        try:
            q = requests.get(u, headers=fetch.H, timeout=90, **k)
            if q.status_code == 200: return q
            print(u[:60], q.status_code, flush=True)
        except Exception as ex: print(repr(ex)[:100], flush=True)
        time.sleep(3 * 2 ** t)
def meta(r):
    ra, dec = r['place']; c = np.cos(np.radians(dec)); d = 29 / 3600.
    q = get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=ra, dec=dec, layer='ls-dr11'))
    x = re.findall(r'>decam (\w+) (\d+) (\w+)</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?MJD ([\d.]+)\)', q.text, re.S) if q else []
    chips = [dict(band=a[0], name='decam-%s-%s' % (a[1], a[2]), chip=a[2], sec=float(a[3]), x=int(a[4]), y=int(a[5]), mjd=float(a[6])) for a in x]
    P = []
    for k in ('stack', 'mean'):
        q = get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/%s.csv' % k, params=dict(ra=ra, dec=dec, radius=28 / 3600., pagesize=5000))
        if q is None: P.append(dict(failed=k)); continue
        P += [dict(cat=k, ra=float(z['raMean']), dec=float(z['decMean']), n=int(z['nDetections']), mags={b: round(float(z[m]), 2) for b, m in zip('gri', ('gPSFMag', 'rPSFMag', 'iPSFMag') if k == 'stack' else ('gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag')) if z.get(m) and float(z[m]) > 0}) for z in csv.DictReader(io.StringIO(q.text))]
    q = get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits', params=dict(ralo=ra - d / c, rahi=ra + d / c, declo=dec - d, dechi=dec + d)); L = 'query failed'
    if q is not None and q.content[:6] == b'SIMPLE':
        T = fits.open(io.BytesIO(q.content))[1].data
        L = [dict(ra=float(t['ra']), dec=float(t['dec']), type=str(t['type']), **{b: round(float(22.5 - 2.5 * np.log10(t['flux_' + b])), 2) for b in 'grz' if t['flux_' + b] > 0}) for t in T]
    return dict(id=r['id'], chips=chips, ps1=P, ls=L)
def probe(a):
    r, c = a; e = dict(kind='viewer', name=c['name'], chip=c['chip'], band=c['band'], ra=r['place'][0], dec=r['place'][1], radius=27.0, probe_only=True, keep_map=True)
    try: q = M.run(e)
    except Exception as ex: return r['id'], dict(name=c['name'], error=repr(ex)[:100])
    m = q.get('_map')
    if m is None: return r['id'], dict(name=c['name'], error=q.get('note', '')[:80])
    sn = m['sn']; pk = (sn == M.maximum_filter(sn, 5)) & (sn >= 3.5); yy, xx = np.mgrid[0:sn.shape[0], 0:sn.shape[1]]; o = []; Ai = np.linalg.inv(m['A'])
    for s in r['sources']:
        t = Ai @ np.array(M.tan(s['ra'], s['dec'], *r['place'])); rr = np.hypot(xx + m['xa'] - m['px'] - t[0], yy + m['ya'] - m['py'] - t[1]) * m['scale']; i1 = rr <= 1.0
        if not i1.any(): o.append(None); continue
        p2 = np.argwhere(pk & (rr <= 2.0))
        o.append(dict(sn_1p0=round(float(sn[i1].max()), 2), bad=int(m['bad'][i1].sum()), peaks=[[round(float(rr[i, j]), 2), round(float(sn[i, j]), 1), round(float(q['zeropoint_gaiaG'] - 2.5 * np.log10(sn[i, j] * q['mf_noise_flux'])), 2)] for i, j in p2]))
    return r['id'], dict(name=c['name'], band=c['band'], sec=c['sec'], utc_mid=q['utc_mid'][:19], limit_5=round(float(q['limit_3p5_mag'] - 2.5 * np.log10(5 / 3.5)), 2), gaia_n=q['gaia_n'], fwhm=q['star_fwhm_arcsec'], src=o)
if __name__ == '__main__':
    res = [r for r in json.load(open(B + '/measured.json')) if G in r['name'] and r.get('sources')]
    with ThreadPoolExecutor(2) as p: mt = list(p.map(meta, res))
    jobs = []; use = {}
    for r, m in zip(res, mt):
        want = {'B': 'g', 'R': 'r'}.get(r['band'], r['band']); ok = [c for c in m['chips'] if c['band'] in 'gri' and c['mjd'] > 56293 and 120 < c['x'] < 1926 and 120 < c['y'] < 3974]
        print(r['id'], len(r['sources']), len(m['chips']), [(c['band'], int(c['mjd']), c['sec']) for c in ok], 'ps1', len(m['ps1']), 'ls', len(m['ls']), flush=True)
        # deepest, same band first, other nights each; chips already chosen for a neighbour region are preferred at equal rank
        ok.sort(key=lambda c: (c['band'] != want, -c['sec'], c['name'] not in use)); n = set(); k = 0
        for c in ok:
            if int(c['mjd'] - .5) in n: continue
            n.add(int(c['mjd'] - .5)); use[c['name']] = 1; jobs.append((r, c)); k += 1
            if k == 4: break
    names = sorted({c['name'] for _, c in jobs}); print(len(names), 'chips', len(jobs), 'jobs', flush=True)
    with ThreadPoolExecutor(2) as x: got = dict(zip(names, x.map(fetch.chip, names)))
    with ProcessPoolExecutor(2) as x: R = list(x.map(probe, [j for j in jobs if got[j[1]['name']]]))
    for m in mt: m['probes'] = [q for i, q in R if i == m['id']]
    json.dump(mt, open(B + '/others3_%s.json' % G, 'w'), indent=1); print('done', [(m['id'], len(m['probes']), sum('error' in q for q in m['probes'])) for m in mt])
