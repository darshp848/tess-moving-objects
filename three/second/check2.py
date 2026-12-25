"""Other-night check for every source in measured.json.
Usage: python check2.py SCRATCH
(1) same sky place in every other image on disk taken on another night (same reduction and S/N map as measure2.py);
(2) Pan-STARRS DR2 stack objects within 2 arcsec (only north of Dec -30)."""
import sys, os, json, glob, time, io, csv
import numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
import measure2 as M
S = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(HERE + '/measured.json'))
# catalogue of other images
others = []
for f in sorted(glob.glob(S + '/img/*.image.fits') + glob.glob(S + '/sec/img/*.image.fits')):
    n = os.path.basename(f).replace('.image.fits', '')
    if not os.path.exists(f.replace('.image.', '.dq.')): continue
    try:
        h = fits.open(f); others.append(dict(kind='viewer', name=n, chip=n.split('-')[-1], band=h[0].header.get('FILTER', '?')[:2].strip(), mjd=h[0].header['MJD-OBS'], w=WCS(h[1].header), shape=h[1].data.shape))
    except Exception as ex: print('skip', n, ex)
for f in sorted(glob.glob(S + '/dlab/*.fits')):
    b = os.path.basename(f)[:-5]; n, ext = b.rsplit('_', 1); h = fits.getheader(f)
    others.append(dict(kind='noirlab raw', name=n, chip='ext %s' % ext, band=h['FILTER'][:2].strip(), mjd=h['MJD-OBS'], w=WCS(h), shape=(h['NAXIS2'], h['NAXIS1'])))
H = {'User-Agent': 'research-client/1.0'}
def ps1(ra, dec):
    if dec < -29.9: return 'not covered (south of -30)'
    for t in range(3):
        try:
            r = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', params=dict(ra=ra, dec=dec, radius=2.0 / 3600, columns='[raMean,decMean,rPSFMag,iPSFMag,primaryDetection]'), headers=H, timeout=60)
            if r.status_code == 200:
                rows = list(csv.DictReader(io.StringIO(r.text)))
                return [dict(ra=float(x['raMean']), dec=float(x['decMean']), r=float(x['rPSFMag']), i=float(x['iPSFMag'])) for x in rows if x.get('raMean')]
        except Exception as ex: err = repr(ex)
        time.sleep(3)
    return 'query failed'
for r in res:
    if 'error' in r: continue
    tm = Time(r['utc_mid']).mjd
    for s in r.get('sources', []):
        chk = []
        for o in others:
            if abs(o['mjd'] - tm) < 0.5: continue
            x, y = o['w'].all_world2pix(s['ra'], s['dec'], 0, quiet=True)
            if not (np.isfinite(x) and -250 < x < o['shape'][1] + 250 and -250 < y < o['shape'][0] + 250): continue
            e = dict(kind=o['kind'], name=o['name'], chip=o['chip'], band=o['band'], ra=s['ra'], dec=s['dec'], probe_only=True)
            try: q = M.run(e)
            except Exception as ex: continue
            if 'max_sn_within_1p2arcsec' not in q: continue
            chk.append(dict(image=o['name'] + ' ' + o['chip'], utc_mid=q['utc_mid'][:16], band=o['band'], max_sn_within_1p2arcsec=q['max_sn_within_1p2arcsec'],
                            limit_3p5_mag=q['limit_3p5_mag'], bad_frac=q['bad_pixel_fraction_within_4arcsec'], gaia_n=q['gaia_n']))
        s['other_nights'] = chk
        s['other_night_detected'] = any(c['max_sn_within_1p2arcsec'] >= 3.5 for c in chk) if chk else None
        s['panstarrs_stack_within_2arcsec'] = ps1(s['ra'], s['dec']); time.sleep(0.3)
        print(r['name'], s['ra'], s['dec'], 'sn', s['sn'], '| other nights:', [(c['image'], c['max_sn_within_1p2arcsec'], c['limit_3p5_mag']) for c in chk], '| PS1:', s['panstarrs_stack_within_2arcsec'], flush=True)
    json.dump(res, open(HERE + '/measured.json', 'w'), indent=1)
