"""Puts accepted places into three/positions.json (same layout as open/positions.json). add.py OBJ image stn mjd ra dec rms sn mag band exptime chip fwhm n_gaia width telescope program"""
import sys, json; from astropy.time import Time
F = '../positions.json'; J = json.load(open(F))
def add(o, image, stn, mjd, ra, dec, rms, sn, mag, band, exp, chip, fwhm, ng, width, tel, prog='', step=''):
    P = [p for p in J[o]['positions'] if p['image'] != image]; P.append(dict(image=image, stn=stn, utc_mid=Time(mjd, format='mjd').isot + 'Z', ra_deg=round(ra, 7), dec_deg=round(dec, 7), rms_ra=rms[0], rms_dec=rms[1], sn=sn, mag=mag, mag_err=round(max(1.09 / sn, .1), 2), band=band, exptime_s=exp, program=prog, n_gaia=ng, width_ratio=width, telescope=tel, chip=chip, fwhm=round(fwhm, 2), session='three-1', step=step, code2_dra=None, code2_ddec=None)); J[o]['positions'] = sorted(P, key=lambda p: p['utc_mid'])
def save(): json.dump(J, open(F, 'w'), indent=1)
