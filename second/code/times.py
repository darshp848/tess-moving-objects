"""Middle of every exposure (UTC) from the header; writes second/images.json. times.py WORKDIR"""
import sys, json, os, glob; from astropy.io import fits; from astropy.time import Time
W = sys.argv[1] + '/'; L = json.load(open('second/images.json'))
def head(f): h = fits.open(f); return [x.header for x in h]
for g in L:
    i = g['id']; f = W + (f"css/{g['object']}_{i}.fits" if i.startswith('g96') else f'img/{i}' if i.startswith('ztf') else f'img/{i}.fits' if 'WFI' not in i else 'img/wfi.fits')
    if not os.path.exists(f): print('no file', i); continue
    H = head(f); h = H[0]
    if 'wrp' in i:
        h = H[1]; t = Time(h['MJD-OBS'], format='mjd', scale='tai').utc + h['EXPTIME'] / 172800; g.update(exptime=h['EXPTIME'], time_from='MJD-OBS (TAI, start) + EXPTIME/2'); g['band'] = i.split('.')[6]
    elif i.startswith('ztf'): a, b = Time(h['SHUTOPEN'], scale='utc'), Time(h['SHUTCLSD'], scale='utc'); t = a + (b - a) / 2; g.update(exptime=h['EXPTIME'], band='r', time_from='middle of SHUTOPEN and SHUTCLSD', check_s=round((Time(h['OBSMJD'], format='mjd') + h['EXPTIME'] / 172800 - t).sec, 2))
    elif i.startswith('g96'): t = Time(h['MJD'], format='mjd', scale='utc'); g.update(exptime=h['EXPTIME'], band='clear', time_from='MJD (middle of the exposure)', check_s=round((Time(h['MJDOSHUT'], format='mjd') + h['EXPTIME'] / 172800 - t).sec, 2))
    elif 'WFI' in i: t = Time(h['DATE-OBS'], scale='utc') + h['EXPTIME'] / 172800; g.update(exptime=h['EXPTIME'], band='R', time_from='DATE-OBS + EXPTIME/2')
    else:
        s = Time(h['MJD-OBS'], format='mjd', scale='utc') + h['EXPTIME'] / 172800; t = s; g.update(time_from='MJD-OBS + EXPTIME/2 (shutter fields are 0)')
        if isinstance(h['SHUTOPEN'], str) and h['SHUTOPEN'].startswith('20'): a, b = Time(h['SHUTOPEN'], scale='utc'), Time(h['SHUTCLOS'], scale='utc'); t = a + (b - a) / 2; g.update(time_from='middle of SHUTOPEN and SHUTCLOS', check_s=round((s - t).sec, 2))
    g['utc_mid'] = t.isot + 'Z'; g.pop('note', None); print(i, g['utc_mid'], g['exptime'], g.get('check_s'))
for n in '034811 035003 035317 035631 040045 040359 040713 041046 041401 041715'.split():
    if not any(n in g['id'] for g in L): L.append(dict(object='A11', id=f'k4m_170108_{n}_ori.fits.fz', stn='U90', utc_mid=None, status='not measured: the archive host reset the connection (tried on 25 December 2026, 00:08 UTC)'))
json.dump(L, open('second/images.json', 'w'), indent=1)
