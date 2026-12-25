"""Measured ground places of P4 in the layout of link/positions.json (branch link-1). Nothing is sent anywhere.   python survey-p/follow/positions.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
G = json.load(open(out('P4r3') / 'ground_all.json')); L = {}
for nm in ('P4', 'P4r2'):
    for v in json.load(open(out(nm) / 'list.json'))['images']: L[v['image']] = v
R = {q['image']: q for f in ('result.json', 'result_b.json') for q in json.load(open(out('P4r3') / f))['images']}; PL = {v['image']: v for f in ('places.json', 'places_b.json') for v in json.load(open(out('P4r3') / f))['places']}; steps = {q['utc']: q for q in json.load(open(out('P4r2') / 'chain.json'))['steps']}
US = {}
for f in (fi.W / 'nights').glob('P4*_0_0_g96*'):
    n = pickle.load(open(f, 'rb'))
    if isinstance(n, dict): US[n['utc']] = n['images']
FAINT = {'2024-09-27 06:01': 21.97, '2024-10-04 04:51': 22.32, '2024-10-23 02:27': 22.41}      # read when round 2 was prepared
pos = []
for g in sorted(G, key=lambda g: g['jd']):
    u = Time(g['jd'], format='jd').iso[:16]; e = dict(stn=dict(DECAM='W84', G96='G96')[g['archive']], utc_mid=Time(g['jd'], format='jd').isot[:23] + 'Z', ra_deg=round(g['ra'], 7), dec_deg=round(g['dec'], 7), rms_ra=round(float(g['sig']), 3), rms_dec=round(float(g['sig']), 3), sn=round(float(g['sn']), 1))
    if g['archive'] == 'G96':
        im = sorted((v for v in L.values() if v['archive'] == 'G96' and v['image'] in US[u]), key=lambda v: v['jd']); q = steps.get(u); e = dict(image=' + '.join(v['image'] for v in im), **e, mag=q['G'] if q else FAINT.get(u), mag_err=round(1.086 / g['sn'], 2), band='unfiltered, on the Gaia G scale', exptime_s=sum(v['exptime'] for v in im), telescope='Mt Lemmon 1.5 m (Catalina Sky Survey)', status='support', note=f'sum of {len(im)} images along the motion; S/N under the limit for one night or a cut not passed' if g['sn'] < 5 or u != '2025-10-15 03:13' else f'sum of {len(im)} images along the motion; passes the spot cuts at the limit')
        if u.startswith('2024-0') or u.startswith('2024-10'): e['note'] += '; also used to narrow the region of round 2'
    else:
        im = g.get('image'); q = R.get(im); v = PL.get(im) or next(v for v in L.values() if v['archive'] == 'DECAM' and abs(v['jd'] - g['jd']) < .01); mg = g.get('G') or 22.58; e = dict(image=v['ccd'], **e, mag=round(float(mg), 2), mag_err=round(1.086 / g['sn'], 2), band=f"{v['filt']} image, on the Gaia G scale of its stars", exptime_s=v['exptime'], expnum=v['ccd'].split()[1].split('-')[0], chip=v['ccd'].split('-')[1], telescope='Blanco 4 m, DECam', status='passes' if (q is None or q['counts']) else 'support', note='round 1, region from TESS alone' if q is None else 'round 3, place written before' if q['counts'] else 'round 3; S/N is high, but the image was below the depth rule')
    pos.append(e)
J = {'P4': dict(object='P4', status='one program; second program and review running', source='survey-p, 25 December 2026, AI session; nothing was sent to anyone', note='Star tie: Gaia DR3. Errors hold a floor of 0.2 arcsec (DECam) and 0.4 arcsec (Mt Lemmon) that was set, not measured. Mid-time is the middle of the exposures used.', positions=pos)}
(out('P4r3') / 'positions.json').write_text(json.dumps(J, indent=1)); print(json.dumps([(p['image'][:40], p['stn'], p['utc_mid'], p['sn'], p['mag'], p['status']) for p in pos], indent=0))
