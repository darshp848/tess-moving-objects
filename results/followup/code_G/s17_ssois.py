"""Session G: every exposure that CADC SSOIS lists on worker B's orbit of the S17 1-4 source, all telescopes. s17_ssois.py FIT.json MJD0 MJD1
Lists only (no pixels). The orbit holds from MJD 58735 to 58820; outside that the places are extrapolations."""
import sys, json, csv, io, numpy as np
sys.path.insert(0, '/root/work/g_s17/b'); import archives as A
from astropy.time import Time
F = json.load(open(sys.argv[1])); e = F['elements']; a, b = float(sys.argv[2]), float(sys.argv[3]); d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
p = dict(lang='en', search='orbel', epoch=f"{F['epoch_mjd_tdb'] + 2400000.5:.5f}", a=f"{e['a']:.7f}", e=f"{e['e']:.7f}", i=f"{e['i']:.6f}", longi=f"{e['node']:.6f}", peri=f"{e['peri']:.6f}", anom=f"{e['M']:.6f}", epoch1=d(a), epoch2=d(b), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
s = A.get(A.SSOIS, p, timeout=120).text
if not s.startswith('Image'): print('SSOIS:', s[:300]); sys.exit()
R = list(csv.DictReader(io.StringIO(s), delimiter='\t')); T = {}
for r in R: T[r['Telescope/Instrument']] = T.get(r['Telescope/Instrument'], 0) + 1
print(len(R), 'rows', T); out = []
for r in R:
    if 'ZTF' in r['Telescope/Instrument'] or 'WISE' in r['Telescope/Instrument']: continue
    out.append(r); print('  ', r['Telescope/Instrument'], r['Image'].split()[0], r['MJD'], r['Filter'], r['Exptime'], r['Object_RA'], r['Object_Dec'])
json.dump(out, open('/root/work/g_s17/ssois.json', 'w'))
