"""Session F, T2: place of the TNO-8 branch orbits of a peak at mid Sector 88 (and 34), seen from TESS, on camera 1.  t2.py PEAK"""
import sys, json, numpy as np, cloud as c, t8
from search import orbit, known
pk = sys.argv[1]; nm, x, sec = c.PEAKS[pk]; T = t8.Track(sec, c.track(nm, x)[0]); m = known.mids(); out = {}
for S in (88, 34):
    jd = m[S]; ob = known.tess(S); H = {k: known.field(S, 1, k) for k in (1, 2, 3, 4)}
    for b in t8.BR:
        s = T.sample(t8.TNO8, *b, n=400, seed=1); g = s['chi'] - T.chi_lin <= 9.21
        if g.sum() < 20: continue
        O = orbit.Orbits(s['bary'][g], s['jd'][g], min(jd, s['jd'].min()) - 5, max(jd, s['jd'].max()) + 5, h=4.); u, d, r = O.seen(jd, ob(jd - 2457000)); ra, de = known.unit2sky(u); row = dict(ra=[round(float(v), 3) for v in np.percentile(ra, [2.5, 50, 97.5])], dec=[round(float(v), 3) for v in np.percentile(de, [2.5, 50, 97.5])], r=round(float(np.median(r)), 2), delta=round(float(np.median(d)), 2), ccd={})
        for k, h in H.items():
            px, py = known.sky2pix(known.wcs_of(h), ra, de); on = (px > -.5) & (px < 2047.5) & (py > -.5) & (py < 2047.5)
            if on.any(): row['ccd'][k] = dict(share=round(float(on.mean()), 3), x=[round(float(v)) for v in np.percentile(px[on], [2.5, 50, 97.5])], y=[round(float(v)) for v in np.percentile(py[on], [2.5, 50, 97.5])])
        out[f'S{S} {t8.name(b)}'] = row; print(f'S{S}', t8.name(b), json.dumps(row), flush=True)
json.dump(out, open(t8.W + f't2_{pk}.json', 'w'), indent=1)
