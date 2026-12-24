"""Exposure lists from CADC SSOIS for the reviewer's orbit, one query per year with elements osculating in that year. ssois.py p2"""
import sys, json, csv, io, time, numpy as np, requests; sys.path.insert(0, '/root/work/rev'); import orb
from astropy.time import Time
k = sys.argv[1]; F = json.load(open(f'/root/work/rev/fit13_{k}.json'))[k]; T = orb.Traj(np.array(F['Xj']), F['jd0'], 2456000., 2461100.); S = requests.Session(); S.headers['User-Agent'] = 'astro-review-client'; out = []
for y in range(int(sys.argv[2]), int(sys.argv[3])):
    jd = Time(f'{y}-07-01').jd; i = np.argmin(abs(T.t - jd)); el = orb.elements(T.S[i, 0], T.t[i])
    q = dict(lang='en', search='orbel', epoch=f"{T.t[i]:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=f'{y} 01 01', epoch2=f'{y + 1} 01 01', eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    for a in range(3):
        try:
            s = S.get('https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl', params=q, timeout=(10, 120)).text
            if s.startswith('Image'): break
        except Exception as e: s = 'ERR ' + str(e)[:80]
        time.sleep(5 * (a + 1))
    if not s.startswith('Image'): print(y, 'FAILED', s[:100], flush=True); continue
    rows = list(csv.DictReader(io.StringIO(s), delimiter='\t')); tel = {}
    for r in rows: tel[r['Telescope/Instrument']] = tel.get(r['Telescope/Instrument'], 0) + 1
    print(y, tel, flush=True); out += rows
    json.dump(out, open(f'/root/work/rev/ssois_{k}.json', 'w'))
for r in out:
    if not any(t in r['Telescope/Instrument'] for t in ('ZTF', 'WISE', 'Pan-STARRS', 'SkyMapper', 'Skymapper', 'ATLAS', 'TESS')): print(r['Telescope/Instrument'], r['Image'], r['MJD'], r['Filter'], r['Exptime'], r['Object_RA'], r['Object_Dec'])
