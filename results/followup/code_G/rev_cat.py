"""Reviewer: deep catalogue sources near each measured place of p1 and p2.
One query at a time to NOIRLab Data Lab TAP; LS DR10 tractor and NSC DR2 object, radius 3 arcsec.
Usage: rev_cat.py obs.json out.json"""
import sys, json, time, io, csv, os, math, requests
U = 'https://datalab.noirlab.edu/tap/sync'
H = {'User-Agent': 'python-requests research-script'}
def q(adql):
    for k in range(8):
        try:
            r = requests.post(U, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql), headers=H, timeout=180)
            if r.status_code == 200 and not r.text.lstrip().startswith('<'):
                return list(csv.DictReader(io.StringIO(r.text)))
            err = '%d %s' % (r.status_code, r.text[:300].replace('\n', ' '))
        except Exception as e: err = repr(e)[:200]
        print('   retry', k, err, flush=True); time.sleep(60)
    return None
obs = json.load(open(sys.argv[1])); out = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
T = {'ls': "SELECT ra, dec, type, mag_g, mag_r, mag_i, mag_z, nobs_g, nobs_r, nobs_i, nobs_z, shape_r FROM ls_dr10.tractor WHERE 't'=Q3C_RADIAL_QUERY(ra, dec, %.6f, %.6f, %.6f)",
     'nsc': "SELECT id, ra, dec, ndet, mjd, deltamjd, gmag, rmag, imag, zmag, class_star, fwhm, pmra, pmdec FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra, dec, %.6f, %.6f, %.6f)"}
for cat in ('nsc', 'ls'):
    for o, L in obs.items():
        for t, ra, de, s, nm in L:
            key = cat + ' ' + o + ' ' + nm
            if key in out and out[key] is not None: continue
            rows = q(T[cat] % (ra, de, 3. / 3600))
            if rows is not None:
                for r in rows: r['sep'] = round(3600 * math.hypot((float(r['ra']) - ra) * math.cos(math.radians(de)), float(r['dec']) - de), 3)
            out[key] = rows; json.dump(out, open(sys.argv[2], 'w'), indent=1)
            print(time.strftime('%H:%M:%S', time.gmtime()), key, 'mjd %.3f' % t, 'FAILED' if rows is None else rows, flush=True); time.sleep(2)
