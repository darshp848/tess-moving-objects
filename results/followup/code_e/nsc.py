"""NOIRLab Source Catalog DR2 (all public DECam exposures to autumn 2019): every measurement near the predicted places."""
import sys, json, time, csv, io, requests, numpy as np
UA = {'User-Agent': 'python-requests'}
def q(s, tries=12):
    for i in range(tries):
        try:
            r = requests.get('https://datalab.noirlab.edu/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s, MAXREC=300000), timeout=(15, 180), headers=UA)
            if r.ok and not r.text.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
            e = r.text[:3000]; e = e[e.find('ERROR'):][:300]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(4 + 3 * i)
    raise RuntimeError(e)
if __name__ == '__main__':
    print(q("SELECT column_name FROM tap_schema.columns WHERE table_name='nsc_dr2.meas'"))
    for a, b in ((58635, 58645), (58657.3, 58657.5), (58695.0, 58695.2), (58703, 58703.1), (58616.2, 58616.3), (58622.2, 58622.3)):
        r = q(f"SELECT exposure,mjd,filter,exptime,depth95,fwhm FROM nsc_dr2.exposure WHERE mjd BETWEEN {a} AND {b}"); L = {x['exposure'][:17]: x for x in r}; print(a, len(r))
        for l in open('/root/work/fu13/pred.txt'):
            f = l.split()
            if a <= float(f[2]) <= b: print('  ', f[0], f[1], f[3], [(k, x['depth95'], x['fwhm']) for k, x in L.items() if k[:15] == f[1][:15]])
