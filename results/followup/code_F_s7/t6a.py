"""Session F, T6a: unused DECam exposures at the places of orbit F1 (or F2). Pixels from DR11; NSC objects for 2016-03-03.
    t6a.py pix TAG | t6a.py nsc TAG"""
import sys, json, numpy as np, pix3, t8
W = t8.W; cmd, tag = sys.argv[1:3]; pr = json.load(open(W + f'pred_{tag}.json'))
if cmd == 'pix':
    out = {}
    for q in pr:
        if not q['exposure'].startswith(('c4d_2001', 'c4d_2002', 'c4d_1912', 'c4d_191113', 'c4d_1510')): continue
        C = np.array(q['cov']) + np.eye(2) * (1 / 5.99)       # at least 1 arcsec radius at chi2 = 5.99
        r = dict(branch=tag, exposure=q['exposure'], mjd_mid=q['mjd_mid'], filter='?', ra=q['ra'], dec=q['dec'], cov=C.tolist()); o = pix3.one(r, half=1250, nshift=50); out[q['exposure']] = o
        print(q['exposure'], o['status'], {k: o.get(k) for k in ('ccd', 'depth5', 'peaks_sn5', 'transient_starlike', 'shifted_with_candidate', 'centre_sn')}, 'others', [(a, b) for a, b, _ in (o.get('other_nights') or [])], flush=True)
        for p in o.get('inside', []): print('     inside 95%:', {k: p[k] for k in ('E', 'N', 'sn', 'others_max', 'others_n', 'fwhm_ratio', 'mag', 'chi2')}, 'RA %.5f Dec %.5f' % (p['ra'], p['dec']), 'CANDIDATE' if p in o['candidates'] else '', flush=True)
        json.dump(out, open(W + f't6a_pix_{tag}.json', 'w'))
if cmd == 'nsc':
    from tap import q as tap
    p = next(x for x in pr if x['exposure'] == 'c4d_160303_025255'); m = tap(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,ndetvr,vrmag,vrerr,fwhm,class_star,flags FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{p['ra']},{p['dec']},0.09)"); json.dump(dict(pred=p, objects=m), open(W + f't6a_nsc_{tag}.json', 'w')); print(len(m), 'objects')
