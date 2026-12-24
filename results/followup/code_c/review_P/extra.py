"""Images the claim did not test: predicted from the reviewer's orbit, measured with the same blind code."""
import json, sys, time, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import measure as Mz, eph
W = Mz.W; o = json.load(open(W + 'myorbit.json')); S = o['state_bary_icrf_au_aud']; T0 = o['epoch_jd_tdb']
L = [('c4d_201025_015345', 'i', 59147.07952, ['decam-948344-N8']), ('c4d_201121_005754', 'i', 59174.04074, ['decam-956299-N19']),
     ('c4d_180911_033624', 'r', 58372.15054, ['decam-771887-S17', 'decam-771887-S16']), ('c4d_180911_033735', 'g', 58372.15162, ['decam-771888-S17', 'decam-771888-S16']),
     ('c4d_191008_041156', 'i', 58764.17548, ['decam-901457-S6', 'decam-901457-S7'])]
pl = eph.places(S, T0, [eph.site_bary(x[2]) for x in L]); out = []
for (im, b, mjd, chips), p in zip(L, pl):
    for c in chips:
        x = dict(image=im, chip=c, band=b, mjd=mjd, ra_pred=p[0], dec_pred=p[1], tag='e_')
        try: r = Mz.run(x)
        except Exception as e: r = dict(image=im, chip=c, fail=repr(e)[:200])
        out.append(r); json.dump(out, open(W + 'extra.json', 'w'), indent=0)
        print(time.strftime('%H:%M:%S', time.gmtime()), im, c, b, 'pred %.6f %.6f' % (p[0], p[1]), 'xy %.0f %.0f' % (r.get('x_wcs', np.nan), r.get('y_wcs', np.nan)), r.get('fail', ''), 'dt %.1f SN %.1f chance %.4f off %.2f %.2f w %.2f mag %.2f lim5 %.2f bad %s' % tuple(r.get(k, np.nan) for k in ('dt_s', 'peak_sn', 'chance_frac', 'd_ra_arcsec', 'd_dec_arcsec', 'width_ratio', 'mag', 'lim5', 'bad_near')), flush=True)
