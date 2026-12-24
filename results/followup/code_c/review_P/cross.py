"""Is there a fixed source at each measured place? Look at the same sky place on another night."""
import json, re, sys, time, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import measure as Mz
W = Mz.W
M = [m for m in json.load(open(W + 'meas.json')) if 'ra' in m]
seen = set(); out = []
for m in M:
    night = m['image'][4:10]
    if night in seen: continue
    seen.add(night); ex = []
    for layer in ('ls-dr10', 'ls-dr11'):
        r = Mz.get('https://www.legacysurvey.org/viewer/exposures/?ra=%.5f&dec=%.5f&layer=%s' % (m['ra'], m['dec'], layer), timeout=60)
        if r is None: continue
        for b in re.split(r'(?=CCD\s*<a)', r.text)[1:]:
            c = re.search(r'/viewer/ccd/[\w-]+/(decam-\d+-\w+)\.xhtml', b); k = re.search(r'c4d_(\d{6})_\d{6}', b); t = re.sub('<[^>]*>', ' ', b); fl = re.search(r'decam\s+(\w)\s+\d+', t); s = re.search(r'([\d.]+)\s*sec', t)
            if c and k and fl and s: ex.append(dict(chip=c.group(1), image=k.group(0), night=k.group(1), band=fl.group(1), exp=float(s.group(1))))
        if ex: break
    nights = sorted(set(e['night'] for e in ex))
    oth = [e for e in ex if abs(int(e['night']) - int(night)) > 1]
    oth.sort(key=lambda e: (e['band'] != m['band'], -e['exp']))
    rec = dict(image=m['image'], night=night, ra=m['ra'], dec=m['dec'], band=m['band'], mag=m.get('mag'), sn=m['peak_sn'], n_exposures_listed=len(ex), nights_listed=nights, checks=[])
    for e in oth[:2]:
        x = dict(image=e['image'], chip=e['chip'], band=e['band'], mjd=float('nan'), ra_pred=m['ra'], dec_pred=m['dec'], tag='x_')
        try: r = Mz.run(x)
        except Exception as err: r = dict(fail=repr(err)[:100])
        rec['checks'].append(dict(image=e['image'], chip=e['chip'], band=e['band'], exp=e['exp'], fail=r.get('fail'), peak_sn_within_2as=r.get('peak_sn'), off=[r.get('d_ra_arcsec'), r.get('d_dec_arcsec')], lim5=r.get('lim5'), mag=r.get('mag')))
        print(time.strftime('%H:%M:%S', time.gmtime()), m['image'], m['band'], 'mag %.2f' % (m.get('mag') or np.nan), '| other night', e['image'], e['band'], e['exp'], 'S/N max within 2": %s  5-sigma limit %s %s' % (r.get('peak_sn'), r.get('lim5'), r.get('fail', '')), flush=True)
    rec['ls_near'] = m.get('ls_near'); out.append(rec); json.dump(out, open(W + 'cross.json', 'w'), indent=1)
