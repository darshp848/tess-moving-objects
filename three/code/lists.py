"""Image lists along the paths: month by month, only months in which the object is brighter than a limit and 45 deg from the Sun.
lists.py nsa|nsc|cadc|eso OUT.json"""
import os, sys, csv, io, json, time, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; Z = np.load(S + '/q/path.npz'); JD = Z['jd']; LIM = dict(A33=23.6, A34=23.3, A35=23.2)
def post(u, q, n=4):
    e = ''
    for k in range(n):
        try:
            r = requests.post(u, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', MAXREC=200000, QUERY=q), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=90); t = r.text
            if r.status_code == 200 and '<VOTABLE' not in t[:300]: return list(csv.DictReader(io.StringIO(t.strip())))
            e = f'{r.status_code} {t[:200]}'
            if r.status_code == 429: time.sleep(20)
        except Exception as x: e = repr(x)[:150]
        time.sleep(2 * 2**k)
    return [dict(error=e)]
def months():
    for o in ('A33', 'A34', 'A35'):
        m = Z[o]
        for i in range(0, len(JD) - 15, 15):
            q = m[i:i + 16]
            if q[:, 7].min() > LIM[o] or JD[i] < 2451545 - 700: continue
            ra = np.degrees(np.unwrap(np.radians(q[:, 0]))); c = np.cos(np.radians(q[:, 1].mean())); rad = np.hypot((ra - ra.mean()) * c, q[:, 1] - q[:, 1].mean()).max() + 3 * q[:, 2].max() / 3600 + .05; yield o, JD[i], JD[i + 15], float(ra.mean() % 360), float(q[:, 1].mean()), float(rad)
def nsa(a):
    o, t0, t1, ra, de, rad = a; f = lambda j: str(np.datetime64('1858-11-17') + np.timedelta64(int(j - 2400000.5), 'D'))
    return post('https://datalab.noirlab.edu/tap/sync', f"select s_ra,s_dec,instrument_name,telescope_name,obs_bandpass,t_min,exptime,proctype,prodtype,archive_file,proposal_id,release_date from ivoa_nsa.siav1 where 't'=q3c_radial_query(s_ra,s_dec,{ra:.4f},{de:.4f},{rad+1.2:.3f}) and t_min between {t0-2400000.5:.2f} and {t1-2400000.5:.2f}") if NSA else []
def nsc(a):
    o, t0, t1, ra, de, rad = a; return post('https://datalab.noirlab.edu/tap/sync', f"select exposure,instrument,mjd,ra,dec,filter,exptime,depth95 from nsc_dr2.exposure where 't'=q3c_radial_query(ra,dec,{ra:.4f},{de:.4f},{rad+1.2:.3f}) and mjd between {t0-2400000.5:.2f} and {t1-2400000.5:.2f}")
def cadc(a):
    o, t0, t1, ra, de, rad = a; return post('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', f"select o.collection,o.observationID,o.instrument_name,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,o.target_name,p.dataRelease,p.productID,p.calibrationLevel,o.proposal_id from caom2.Observation o join caom2.Plane p on o.obsID=p.obsID where p.time_bounds_lower between {t0-2400000.5:.2f} and {t1-2400000.5:.2f} and o.collection not in ('TESS','JCMT','VLASS','DRAO','APASS','NEOSSAT','CFHTTERAPIX') and intersects(circle('ICRS',{ra:.4f},{de:.4f},{rad:.3f}),p.position_bounds)=1")
def eso(a):
    o, t0, t1, ra, de, rad = a; c = np.cos(np.radians(de)); return post('https://archive.eso.org/tap_obs/sync', f"select dp_id,instrument,ra,dec,mjd_obs,exposure,filter_path,object,prog_id,release_date from dbo.raw where mjd_obs between {t0-2400000.5:.2f} and {t1-2400000.5:.2f} and dp_cat='SCIENCE' and instrument in ('OMEGACAM','WFI','FORS1','FORS2','EFOSC','VIMOS') and dec between {de-rad-.6:.3f} and {de+rad+.6:.3f} and ra between {ra-(rad+.6)/c:.3f} and {ra+(rad+.6)/c:.3f}")
NSA = True
if __name__ == '__main__':
    M = list(months()); f = globals()[sys.argv[1]]; done = [0]; out = []
    with ThreadPoolExecutor(4) as p:
        for a, r in zip(M, p.map(f, M)):
            out += [dict(q, obj=a[0], jd0=a[1]) for q in r]; done[0] += 1
            if done[0] % 40 == 0: print(done[0], len(M), len(out), flush=True)
    json.dump(out, open(sys.argv[2], 'w')); print(sys.argv[1], 'months', len(M), 'rows', len(out), 'errors', sum('error' in q for q in out), [q for q in out if 'error' in q][:2])
