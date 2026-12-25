"""Data Lab (NOIRLab): exposures of NSC DR2 and DELVE DR3 whose field holds an object, and the catalogued detections at its place. usage: datalab.py tables | near OBJ ... | meas OBJ ..."""
import sys, csv, json, os, urllib.parse, numpy as np, lists, pred; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
U = 'https://datalab.noirlab.edu/tap/sync'
def q(s, t=100, n=3): return lists.get(U, urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', MAXREC=1000000, QUERY=s)).encode(), n=n, t=t)
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'tables':
        print(q("select column_name from tap_schema.columns where table_name='delve_dr3.mc_exposure'", 40)[:600]); print(q("select column_name from tap_schema.columns where table_name='delve_dr3.mc_meas'", 40)[:900])
        for y in range(2004, 2020):
            a, b = Time([f'{y}-01-01', f'{y+1}-01-01']).mjd; t = q(f'select exposure,instrument,ra,dec,mjd,filter,exptime,depth95 from nsc_dr2.exposure where mjd between {a} and {b}'); open(f'/tmp/w/q/nsc_{y}.csv', 'w').write(t); print(y, t.count('\n'), t[:60].replace('\n', ' '), flush=True)
    if w == 'near':
        for o in sys.argv[2:]:
            p = lists.path(o); m = Time([r['utc'] for r in p]).mjd; R = np.degrees(np.unwrap(np.radians([float(r['ra']) for r in p]))); D = [float(r['dec']) for r in p]; dm = [float(r['dmag']) for r in p]; out = []
            for y in range(2004, 2020):
                for e in csv.DictReader(open(f'/tmp/w/q/nsc_{y}.csv')):
                    t = float(e['MJD' if 'MJD' in e else 'mjd']); r, d = np.interp(t, m, R), np.interp(t, m, D); dx = ((float(e['ra']) - r + 180) % 360 - 180) * np.cos(np.radians(d)); dy = float(e['dec']) - d; lim = dict(c4d=1.1, k4m=.35, ksb=.75)[e['instrument']]
                    if np.hypot(dx, dy) < lim: out.append(dict(e, pra=float(r % 360), pdec=float(d), dmag=float(np.interp(t, m, dm))))
            json.dump(out, open(f'/tmp/w/q/nsc_{o}.json', 'w'), indent=0); print(o, len(out), 'exposures; years', {y: sum(Time(float(e['mjd']), format='mjd').isot[:4] == str(y) for e in out) for y in range(2004, 2020)})
