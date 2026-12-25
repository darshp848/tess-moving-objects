"""Single measurements of NSC DR2 around predicted places. nscmeas.py TABLE.txt(markdown rows) RADIUS_arcsec"""
import sys, os, json, numpy as np, csv, io, time, decam
def q(s, n=40):
    for k in range(n):
        try: t = decam.get('https://datalab.noirlab.edu/tap/sync', tries=1, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).decode()
        except Exception as e: t = repr(e)
        if t.lstrip()[:8] == 'exposure': return list(csv.DictReader(io.StringIO(t.strip())))
        time.sleep(4 + 2 * k)
    raise RuntimeError(t[-300:])
rad = float(sys.argv[2]) / 3600; from concurrent.futures import ThreadPoolExecutor
def one(l):
    c = [x.strip() for x in l.strip().strip('|').split('|')]; ra, de = float(c[4]), float(c[5])
    try: R = q(f"select exposure,ccdnum,mjd,ra,dec,mag_auto,magerr_auto,mag_aper2,fwhm,class_star,flags,x,y,objectid from nsc_dr2.meas where 't'=q3c_radial_query(ra,dec,{ra},{de},{rad}) and exposure='{c[0]}'")
    except Exception as e: return c, None, str(e)[:120]
    for r in R: r['dE'] = round((float(r['ra']) - ra) * np.cos(np.radians(de)) * 3600, 2); r['dN'] = round((float(r['dec']) - de) * 3600, 2)
    return c, sorted(R, key=lambda r: np.hypot(r['dE'], r['dN'])), ''
with ThreadPoolExecutor(2) as p:
    for c, R, e in p.map(one, [l for l in open(sys.argv[1]) if l.startswith('| c4d')]):
        print(c[0], c[1], 'sigma', c[6], 'depth', c[7], 'sources in the circle:', None if R is None else len(R), e, [(r['dE'], r['dN'], r['mag_auto'][:5], r['magerr_auto'][:4], r['fwhm'][:4], 'ccd' + r['ccdnum']) for r in (R or [])[:4]], flush=True)
