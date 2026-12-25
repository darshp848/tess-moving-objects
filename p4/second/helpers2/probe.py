"""Same sky place on other nights: choose chips, fetch, probe. Writes probes.json."""
import sys, os, json
import numpy as np
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from astropy.time import Time
import measure2_wide as M, fetch
B = os.path.dirname(os.path.abspath(__file__)); M.S = B
NC = int(sys.argv[2]) if len(sys.argv) > 2 else 3
def near(n):  # peaks S/N>=3.5 within 2.5 arcsec, with flux magnitude
    return None
def probe(a):
    s, c = a
    e = dict(kind='viewer', name=c['name'], chip=c['chip'], band=c['band'], ra=s['ra'], dec=s['dec'], probe_only=True, keep_map=True)
    try: q = M.run(e)
    except Exception as ex: return dict(name=c['name'], error=repr(ex)[:100])
    m = q.pop('_map', None)
    if m is None: return dict(name=c['name'], band=c['band'], error=q.get('note', 'no map'))
    sn, rr = m['sn'], m['rr']; zp = q['zeropoint_gaiaG']; nf = q['mf_noise_flux']
    o = dict(name=c['name'], band=c['band'], sec=c['sec'], utc_mid=q['utc_mid'][:19], sn_1p0=round(float(sn[rr <= 1.0].max()), 2), limit_3p5=q['limit_3p5_mag'], limit_5=round(q['limit_3p5_mag'] - 2.5 * np.log10(5 / 3.5), 2), gaia_n=q['gaia_n'], fwhm=q['star_fwhm_arcsec'], bad_1p0=int(m['bad'][rr <= 1.0].sum()))
    pk = (sn == M.maximum_filter(sn, 5)) & (sn >= 3.5) & (rr <= 2.0)
    o['peaks_2arcsec'] = [dict(r=round(float(rr[i, j]), 2), sn=round(float(sn[i, j]), 1), mag=round(float(zp - 2.5 * np.log10(sn[i, j] * nf)), 2)) for i, j in zip(*np.where(pk))]
    o['deep_enough'] = bool(o['limit_5'] >= s['mag_gaiaG_scale']); return o
def main():
    P = json.load(open(B + '/others.json')); jobs = []
    for k, p in enumerate(P):
        t = Time(p['utc']).mjd
        ok = [c for c in p['chips'] if abs(c['mjd'] - t) > 0.6 and 35 < c['x'] < 2010 and 35 < c['y'] < 4059]
        ok.sort(key=lambda c: (c['band'] != p['band'], {'z': 1}.get(c['band'], 0) if p['band'] != 'z' else 0, -c['sec']))
        nights = set(); pick = []
        for c in ok:
            if int(c['mjd'] - .5) in nights: continue
            nights.add(int(c['mjd'] - .5)); pick.append(c)
            if len(pick) == NC: break
        jobs += [(k, p['s'], c) for c in pick]
    names = sorted({c['name'] for _, _, c in jobs}); print(len(names), 'chips', flush=True)
    with ThreadPoolExecutor(2) as x: got = dict(zip(names, x.map(fetch.chip, names)))
    jobs = [j for j in jobs if got[j[2]['name']]]
    with ProcessPoolExecutor(2) as x: R = list(x.map(probe, [(s, c) for _, s, c in jobs]))
    for p in P: p['probes'] = []
    for (k, _, _), r in zip(jobs, R): P[k]['probes'].append(r)
    json.dump([{a: p[a] for a in ('id', 's', 'probes')} for p in P], open(B + '/probes.json', 'w'), indent=1)
    for p in P:
        print(p['id'], p['s']['ra'], p['s']['dec'], 'sn', p['s']['sn'], 'mag', p['s']['mag_gaiaG_scale'], 'w', p['s']['width_rel_stars'], p['s']['axis_ratio'])
        for r in p['probes']: print('     ', r)
if __name__ == '__main__': main()
