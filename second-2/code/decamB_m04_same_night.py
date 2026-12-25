"""Extra check for M04: is the source also in exposures of the same night (minutes apart)?
This does not count for rule 4. It only tells a sky source from a noise peak.
Usage: python3 -I decamB_m04_same_night.py DATADIR OUTDIR"""
import sys, json, importlib.util, numpy as np
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
spec = importlib.util.spec_from_file_location('m', __file__.replace('decamB_m04_same_night.py', 'decamB_measure.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
D, OUT = sys.argv[1], sys.argv[2]
o = json.load(open(f'{OUT}/raw_M04.json')); s = o['_srcs'][0]
gfn, pfn = f'{D}/gaia_414278_N14.csv', f'{D}/ps1mean_414278_N14.csv'
out = []
for e in (414277, 414279):
    R = m.chip(e, 'N14', 'r', gfn, pfn)
    x, y = [float(v) for v in R['wcs'].all_world2pix(s['ra'], s['dec'], 0)]
    pk, mx = m.peaks(R, x, y, 1.0 / m.PIX, 3.5)
    pk3, mx3 = m.peaks(R, x, y, 3.0 / m.PIX, 3.5)
    out.append(dict(image=f'DECam exposure {e} N14 r, same night', utc_mid=R['t_mid'].isot[:21], limit_5sigma_mag=round(m.lim5(R, x, y), 2),
                    fwhm_arcsec=round(R['fwhm_px'] * m.PIX, 2), best_snr_within_1arcsec_of_source=round(mx, 2), best_snr_within_3arcsec_of_source=round(mx3, 2),
                    dq_values_near=sorted(set(int(v) for v in R['dq'][int(y)-5:int(y)+6, int(x)-5:int(x)+6].ravel() if v))))
json.dump(out, open(f'{OUT}/m04_same_night.json', 'w'), indent=1); print(json.dumps(out, indent=1))
