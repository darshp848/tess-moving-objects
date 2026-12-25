"""Lists of images (no pixels) that may hold P4 on their own date, month by month along the path of the old orbit.  lists4.py nsa|cadc|eso|viewer OUT.json"""
import os, sys, csv, io, json, re, time, requests, numpy as np, core
from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; O = json.load(open(S + '/wt/survey-p/survey-p/follow/P4r3/orbit.json')); X = np.array(O['state_barycentric_icrf_au_auperday']); UA = {'User-Agent': 'astro-research-client/1.0'}
def places(jd, stn=None): jd = np.atleast_1d(np.asarray(jd, float)); t = core.utc2tdb(jd); ob = core.earth(t) if stn is None else core.ground(jd, stn); D = core.look(X, O['epoch_jd_tdb'], t, ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; return np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360, np.degrees(np.arcsin(D[:, 2]))
JD = np.arange(2451179.5, 2461400, 15.); RA, DE = places(JD)
def post(u, q, n=4):
    e = ''
    for k in range(n):
        try:
            r = requests.post(u, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', MAXREC=200000, QUERY=q), headers=UA, timeout=60); t = r.text
            if r.status_code == 200 and '<VOTABLE' not in t[:300]: return list(csv.DictReader(io.StringIO(t.strip())))
            e = f'{r.status_code} {t[:200]}'
        except Exception as x: e = repr(x)[:150]
        time.sleep(2 * 2**k)
    return [dict(error=e)]
def seg(i): return JD[i] - 2400000.5, JD[i + 1] - 2400000.5, float((RA[i] + RA[i + 1]) / 2), float((DE[i] + DE[i + 1]) / 2), float(np.hypot((RA[i] - RA[i + 1]) * np.cos(np.radians(DE[i])), DE[i] - DE[i + 1]) / 2 + .02)
def nsa(i): a, b, ra, de, rad = seg(i); return post('https://datalab.noirlab.edu/tap/sync', f"select s_ra,s_dec,instrument_name,telescope_name,obs_bandpass,t_min,exptime,proctype,prodtype,archive_file,proposal_id from ivoa_nsa.siav1 where 't'=q3c_radial_query(s_ra,s_dec,{ra:.4f},{de:.4f},{rad+1.2:.3f}) and t_min between {a:.2f} and {b:.2f} and proctype in ('Raw','InstCal','raw','instcal')")
def cadc(i): a, b, ra, de, rad = seg(i); return post('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', f"select o.collection,o.observationID,o.instrument_name,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,o.target_name,p.dataRelease,p.productID,p.calibrationLevel,o.proposal_id,o.proposal_title,o.proposal_pi from caom2.Observation o join caom2.Plane p on o.obsID=p.obsID where p.time_bounds_lower between {a:.2f} and {b:.2f} and o.collection not in ('TESS','JCMT','VLASS','DRAO','APASS','NEOSSAT','CFHTTERAPIX') and intersects(circle('ICRS',{ra:.4f},{de:.4f},{rad:.3f}),p.position_bounds)=1")
def eso(i): a, b, ra, de, rad = seg(i); return post('https://archive.eso.org/tap_obs/sync', f"select dp_id,instrument,ra,dec,mjd_obs,exposure,filter_path,object,prog_id from dbo.raw where mjd_obs between {a:.2f} and {b:.2f} and dp_cat='SCIENCE' and instrument in ('OMEGACAM','WFI','FORS2','EFOSC','VIMOS') and dec between {de-rad-.6:.3f} and {de+rad+.6:.3f} and ra between {ra-rad-.62:.3f} and {ra+rad+.62:.3f}")
def viewer(i):
    a, b, ra, de, rad = seg(i); e = ''
    for k in range(4):
        try: r = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{RA[i]:.5f}', dec=f'{DE[i]:.5f}', layer='ls-dr11'), headers=UA, timeout=60); r.raise_for_status(); break
        except Exception as x: e = repr(x)[:100]; time.sleep(4 * (k + 1))
    else: return [dict(error=e)]
    out = []
    for c, bd, rest in re.findall(r'/viewer/ccd/ls-dr11/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) (.*?)(?=/viewer/ccd/|\Z)', r.text, re.S):
        m = re.search(r'MJD ([\d.]+)', rest); s = re.search(r'([\d.]+) sec', rest)
        if m and a - 10 <= float(m[1]) <= b + 10: out.append(dict(chip=c, band=bd, mjd=float(m[1]), exptime=float(s[1]) if s else 0))
    return out
if __name__ == '__main__':
    f = globals()[sys.argv[1]]; I = range(len(JD) - 1); out = []; n = 0; I = [i for i in I if sys.argv[1] in ('cadc', 'eso', 'nsa') or JD[i] > 2456100]
    with ThreadPoolExecutor(2 if sys.argv[1] == 'viewer' else 4) as p:
        for i, r in zip(I, p.map(f, I)):
            out += [dict(q, i=i) for q in r]; n += 1
            if n % 60 == 0: print(n, len(I), len(out), flush=True)
    json.dump(out, open(sys.argv[2], 'w')); print(sys.argv[1], 'rows', len(out), 'errors', sum('error' in q for q in out), [q for q in out if 'error' in q][:2])
