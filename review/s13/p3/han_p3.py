"""p3 against Candidate-3 of Han et al. 2026 (numbers as quoted in LITERATURE.md and NOTE-FOR-G.md; paper not opened by me).
My ground-only orbit carried to JD 2460000.5, barycentric; distance from the Sun and CCD in the paper's sectors (S67 1-2, S95 1-1, S105 1-2)."""
import sys, os, json, numpy as np
from astropy.time import Time
from astropy.wcs import WCS
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')
import orbit, han_check as hc
O = json.load(open(HERE + 'my_orbit_p3.json')); x = np.array(O['state']); cov = np.array(O['cov']); t0 = O['epoch_jd_tdb']
el = hc.bary_elements(x, t0); sc = np.array([1e-4] * 3 + [1e-8] * 3) * 10; J = np.zeros((5, 6))
for k in range(6):
    d = np.zeros(6); d[k] = sc[k]; J[:, k] = (hc.bary_elements(x + d, t0) - el) / sc[k]
err = np.sqrt(np.diag(J @ cov @ J.T))
paper = dict(name='Candidate-3', a='173 +- 23', e='0.846 +- 0.019', i='21.2', q='26.52 +- 0.08', r=26.6, V=21.9, H=7.6, sectors={67: '1-2', 95: '1-1', 105: '1-2'})
print('mine: a %.1f+-%.1f e %.4f+-%.4f i %.3f+-%.3f q %.3f+-%.3f' % (el[0], err[0], el[1], err[1], el[2], err[2], el[3], err[3]), '| paper', {k: paper[k] for k in 'aeiq'})
out = dict(paper=paper, mine_barycentric_JD2460000p5=dict(a=el[0], e=el[1], i=el[2], q=el[3], node=el[4]), mine_1sigma=dict(a=err[0], e=err[1], i=err[2], q=err[3]), sectors={})
for sec, cc in paper['sectors'].items():
    try: k, h, span = hc.sector_frame(sec, cc)
    except Exception as e: print('sector', sec, 'not reached', str(e)[:80]); continue
    tm = (h['TSTART'] + h['TSTOP']) / 2 + 2457000.0; w = WCS(h)
    ra, de, r = orbit.predict(np.array([tm]), x0=x, t0=t0, geocentric=True); col, row = w.all_world2pix([[ra[0], de[0]]], 0)[0]; rh = hc.helio_r(x, t0, [Time(tm, format='jd').isot])[0]
    on = bool(44 <= col < 2092 and 0 <= row < 2048)
    out['sectors'][sec] = dict(frame=k, date=Time(tm, format='jd').isot[:10], ra=float(ra[0]), dec=float(de[0]), trimmed_x=float(col - 44), y=float(row), on_paper_ccd=on, paper_ccd=cc, r_helio_au=float(rh))
    print('sector %d (%s): x %.0f y %.0f on camera-CCD %s: %s; distance from the Sun %.2f au (paper r %.1f)' % (sec, Time(tm, format='jd').isot[:10], col - 44, row, cc, on, rh, paper['r']), flush=True)
json.dump(out, open(HERE + 'han_check_p3.json', 'w'), indent=1)
