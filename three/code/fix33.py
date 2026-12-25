"""Is the source of 20 February 2017 (A33) fixed? Raw DECam frames of December 2017 of the same field, S/N at that place."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore'); A = sys.argv; sys.argv = ['x', os.environ['S'] + '/ours4.json']; import sia, dlraw, dec16, tie; from astropy.time import Time
RA, DE = 80.917518, 9.041654; r = [z for z in sia.rows(RA, DE, .4) if '_ori' in z['access_url'] and z['date_obs'][:4] == '2017' and float(z['exptime']) >= 60]; L = {}
for z in r: L.setdefault(z['access_url'].split('siaRef=')[1].split('.fits')[0], (z['date_obs'][:16], z['obs_bandpass'][:2].strip(), z['exptime']))
print(len(L), L); n = 0; G = tie.gaia(80.9, 9.04, .35)
for ref, v in sorted(L.items(), key=lambda x: 'rigzY'.find(x[1][1])):
    if n >= 3: break
    c, h = dlraw.chip(ref, RA, DE, -30)
    if not c: continue
    try:
        e = c[0][0]; dlraw.get(ref, e, 0, 0); d, b, w, h = dec16.read(ref, e); ex = float(h['EXPTIME']); C = tie.make(ref, d, b, w, ex, Time(h['DATE-OBS']).mjd + ex / 172800, 25., .2626, 1., 1, 60, G, 2); z = dec16.zero_g(C, 0.); C.zp = z[0]; x, y = C.pix(RA, DE)[0]; print(ref, v, c, 'pixel', x.round(), y.round(), 'fwhm %.2f lim5 (G scale) %.2f' % (C.fwhm, C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'S/N within 1": ', C.at(RA, DE, 1.), 'neighbour star (S/N should be high):', C.at(80.92134, 9.04126, 1.), flush=True); n += C.at(RA, DE, 1.) is not None
    except Exception as x: print(ref, repr(x)[:100])
