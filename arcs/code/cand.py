"""Candidates from the chip tables that are not among the reported positions, with a rough expected S/N."""
import json, numpy as np, pred; from astropy.time import Time
M = dict(A13=dict(g=23.0, r=22.46, i=22.2, z=22.02), A19=dict(g=22.7, r=22.17, i=21.87, z=21.71), A32=dict(g=23.0, r=22.43, i=22.2, z=22.09), A5=dict(g=22.4, r=22.09, i=21.95, z=21.81), A27=dict(g=22.38, r=22.05, i=21.86, z=21.48), A2=dict(g=22.4, r=21.88, i=21.47, z=21.34), A24=dict(g=23.0, r=22.34, i=21.7, z=21.42))
D = dict(g=(24.0, 90), r=(23.6, 90), i=(23.2, 90), z=(22.5, 90), Y=(21.4, 90), u=(23.2, 90))    # DECam 5 sigma, 1.2 arcsec seeing (rough)
out = []; seen = set()
if __name__ != "__main__": FILES = ()
else: FILES = (("decam-dr11", 0), ("decam-dr10", 0), ("90prime-dr11", -.8), ("mosaic-dr11", 0))
for f, off in FILES:
    for q in json.load(open(f'/tmp/w/q/ccds_survey-ccds-{f}.json')):
        k = (q['obj'], q['camera'], int(q['expnum']), q['ccdname'])
        if k in seen: continue
        seen.add(k); T = [Time(p['utc_mid'].rstrip('Z')).mjd for p in pred.old(q['obj']) and json.load(open(pred.R / f"work/{q['obj']}_old.json"))['positions']]; q['old'] = bool(min(abs(np.array(T) - q['mjd'] - q['exptime'] / 172800)) < 1.6 / 1440 if q['camera'] != '90prime' else min(abs(np.array(T) - q['mjd'] - q['exptime'] / 172800)) < 5 / 1440)
        px = dict(decam=.262, mosaic=.26)[q['camera']] if q['camera'] in ('decam', 'mosaic') else .454; b = q['filter'][0]; m = M[q['obj']].get(b, M[q['obj']]['z']) + q['dmag']; d, t0 = D[b]; d += off + 1.25 * np.log10(q['exptime'] / t0) - 2.5 * np.log10(q['fwhm'] * px / 1.2); q['m'] = m; q['esn'] = float(5 * 10 ** (.4 * (d - m))); q['dr'] = f[-4:]; out.append(q)
if FILES: json.dump(out, open('/tmp/w/q/cand.json', 'w'), indent=0)
if __name__ == '__main__':
    for q in sorted(out, key=lambda q: (q['obj'], q['utc'])):
        if not q['old'] and q['esn'] > 2.5: print(q['obj'], q['utc'], f"{q['camera']}-{int(q['expnum'])}-{q['ccdname']}", q['filter'], '%.0fs' % q['exptime'], 'm %.1f' % q['m'], 'S/N~%.0f' % q['esn'], 'xy %.0f %.0f' % (q['x'], q['y']), q['dr'])
