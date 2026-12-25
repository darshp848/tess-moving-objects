"""File check: every line of positions.json against the header of its image (own reading of the time) and against the result of the second program. -> p4/filecheck.json"""
import json, os, numpy as np; from astropy.io import fits; from astropy.time import Time
S = os.environ['S']; H = os.path.dirname(os.path.abspath(__file__)) + '/../'; out = []; M = {}
for f in ('', '2', '3'): M.update({m['id']: m for m in json.load(open(H + f'second/measured{f}.json'))})
A = {a['image']: a for a in json.load(open(H + 'accepted.json'))}; J = json.load(open(H + 'positions.json'))['A36']['positions']
for p in J:
    n = p['image']; e = []
    if n.startswith('decam'): h = fits.getheader(f'{S}/img/{n}.image.fits'); m = float(h['MJD-OBS']) + float(h['EXPTIME']) / 172800; b, x = h['FILTER'][0], float(h['EXPTIME']); sys_ = h.get('TIMESYS')
    elif n.startswith('cfht'): h = fits.getheader(f'{S}/old/{n}.fits'); m = Time(h['DATE-OBS'] + 'T' + h['UTC-OBS']).mjd + float(h['EXPTIME']) / 172800; b, x = h['FILTER'][0], float(h['EXPTIME']); sys_ = 'UTC-OBS'
    else: h = fits.getheader(f'{S}/old/{n}.fits'); from astropy.wcs import WCS; y = float(WCS(h).all_world2pix(p['ra_deg'], p['dec_deg'], 0)[1]); m = Time(float(h['TAI']) / 86400, format='mjd', scale='tai').utc.mjd; m = Time(h['DATE-OBS'] + 'T' + h['TAIHMS'], scale='tai').utc.mjd + (y * .02633 - 26.95) / 86400; b, x = h['FILTER'][0], 53.9; sys_ = 'TAI'
    dt = (Time(p['utc_mid'].rstrip('Z')).mjd - m) * 86400; s = [q for q in M[A[n]['id']]['sources'] if q.get('accepted')]; s = max(s, key=lambda q: q['sn'])
    if abs(dt) > 1: e.append('time')
    if b != p['band'] : e.append('band')
    if (s['ra'], s['dec']) != (p['ra_deg'], p['dec_deg']): e.append('place')
    if any(abs(r - max(a, c)) > .0011 for r, a, c in zip((p['rms_ra'], p['rms_dec']), p['first']['rms'], s['err_total_arcsec'])): e.append('error')
    if p['stn'] != ('W84' if n[0] == 'd' else 'T14' if n[0] == 'c' else '645'): e.append('station')
    out.append(dict(image=n, seconds_off=round(float(dt), 2), time_system=sys_, exptime=x, faults=e)); print(out[-1])
tw = len({(p['utc_mid'], p['stn']) for p in J}) != len(J); json.dump(dict(lines=out, twice=tw, errors=[o for o in out if o['faults']]), open(H + 'filecheck.json', 'w'), indent=1); print('errors', sum(bool(o['faults']) for o in out), 'twice', tw)
