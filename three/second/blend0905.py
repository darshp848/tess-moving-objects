"""2016-09-05: the source sits on a fainter fixed source that is seen on 09-01 and 09-02.
Measure the fixed source on 09-01 (deep, good seeing), then refit 09-05 with that source
held at its sky place and at its 09-01 magnitude. Usage: python blend0905.py SCRATCH"""
import sys, json, os, numpy as np
import measure2 as M
from scipy.optimize import least_squares
S = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(HERE + '/measured.json'))
r5 = [r for r in R if r['name'] == 'c4d_160905_010858_ori'][0]; s5 = r5['sources'][0]
out = {}
fixed = []
for n in ('c4d_160901_020914_ori', 'c4d_160902_025434_ori'):
    q = M.run(dict(kind='noirlab raw', name=n, chip='ext 55 (N23)', band='VR', ra=round(s5['ra'], 5), dec=round(s5['dec'], 5)))
    src = [s for s in q['sources'] if s['dist_from_place_arcsec'] < 2.5]
    print(n, 'fwhm', q['star_fwhm_arcsec'], src)
    fixed.append((n, src))
out['fixed_source_seen'] = [dict(image=n, sources=s) for n, s in fixed]
f = fixed[0][1][0]   # 09-01
# refit 09-05 through a patched run: expose internals by re-running pieces
e = dict(kind='noirlab raw', name='c4d_160905_010858_ori', chip='ext 55 (N23)', band='VR', ra=327.184, dec=-29.53)
# monkeypatch gfit2 use: do it by hand
import types
store = {}
orig = M.gfit
def run_internal():
    # replicate: call run, catching imn/sig/pix2sky through a hook on gfit2
    def hook(im, x0, y0, sig, free=False, half=None):
        store.setdefault('im', im)
        return orig(im, x0, y0, sig, free, half)
    M.gfit = hook; q = M.run(e); M.gfit = orig; return q
q = run_internal(); im = store['im']
s = q['sources'][0]; zp = q['zeropoint_gaiaG']
# star width on 09-05 in px
sig = q['star_fwhm_arcsec'] / 2.3548 / q['pixel_scale_arcsec']
# pixel of the fixed source on 09-05: local linear sky->pixel map from two probes
def pix_of(ra, dec):
    qq = M.run(dict(e, ra=ra, dec=dec, probe_only=True)); return qq['place_pixel_xy_0based']
# finer than 0.1 px: use offsets from the measured source and the pixel scale/orientation (DECam: +x = -Dec? derive from two probes 20" apart)
p0 = np.array(pix_of(s['ra'], s['dec'])); d = 30 / 3600.
pr = np.array(pix_of(s['ra'] + d / np.cos(np.radians(s['dec'])), s['dec'])); pd = np.array(pix_of(s['ra'], s['dec'] + d))
J = np.array([(pr - p0) / 30., (pd - p0) / 30.]).T   # px per arcsec east, north
dE = (f['ra'] - s['ra']) * 3600 * np.cos(np.radians(s['dec'])); dN = (f['dec'] - s['dec']) * 3600
fx, fy = np.array([s['x'], s['y']]) + J @ [dE, dN]
famp = 10 ** (-0.4 * (f['mag_gaiaG_scale'] - zp)) / (2 * np.pi * sig * sig)
print('fixed source offset from 09-05 single fit: dE %.3f dN %.3f arcsec; mag %.2f; amp ratio %.2f' % (dE, dN, f['mag_gaiaG_scale'], famp / (10 ** (-0.4 * (s['mag_gaiaG_scale'] - zp)) / (2 * np.pi * sig * sig))))
h = int(np.ceil(3 * sig)) + 2; xi, yi = int(round(s['x'])), int(round(s['y']))
st = im[yi - h:yi + h + 1, xi - h:xi + h + 1]; yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]; ok = np.isfinite(st)
def res(p, a2):
    m = p[3] + p[0] * np.exp(-((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / (2 * sig * sig)) + a2 * np.exp(-((xx - fx) ** 2 + (yy - fy) ** 2) / (2 * sig * sig))
    return (m - st)[ok]
res_ = {}
for lab, a2 in (('fixed at 09-01 mag', famp), ('fixed source 0.3 mag brighter', famp * 1.318), ('fixed source 0.3 mag fainter', famp / 1.318), ('no fixed source', 0.)):
    p = least_squares(res, [s['x'] and np.nanmax(st), s['x'], s['y'], 0.], args=(a2,)).x
    Ji = np.linalg.inv(J); de, dn = Ji @ [p[1] - s['x'], p[2] - s['y']]
    ra = s['ra'] + de / 3600 / np.cos(np.radians(s['dec'])); dec = s['dec'] + dn / 3600
    res_[lab] = dict(ra=round(ra, 7), dec=round(dec, 7), shift_arcsec_E_N=[round(de, 3), round(dn, 3)], mag=round(zp - 2.5 * np.log10(p[0] * 2 * np.pi * sig * sig), 2))
    print(lab, res_[lab])
out['refit_0905'] = res_
json.dump(out, open(HERE + '/blend0905.json', 'w'), indent=1)
