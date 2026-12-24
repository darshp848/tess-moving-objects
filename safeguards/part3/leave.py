"""After a G3 flag: when was the bright body on the peak's row and index, and what is left of the peak without those hours (+-12 h)? usage: leave.py NAME (all bodies with a G3 flag). Written after the flag was seen."""
import sys; NAME = sys.argv[1]; sys.argv = ['x', NAME]
from g34 import *; import g12
o = []; R0 = [r['name'] for r in judge(P) if r.get('G3_flag')]; BODY = ', '.join(R0)
for (nm, _), e, (c, w) in ((a, e, i) for a, e in zip(bod, E) if a[0] in R0 for i in W.items()):
    t = e[:, 0]; q = P(t); on = (q > -.5).all(1)
    xy = w.all_world2pix(e[:, 1:3], 0, quiet=True); ins = (np.hypot(*(w.all_pix2world(xy, 0) - e[:, 1:3]).T) < .02) & (xy > -.5).all(1) & (xy < 2047.5).all(1); jo, jp = ridx(xy[:, 0])[1], ridx(q[:, 0])[1]
    for ori, d in (('copied', jo - jp), ('mirrored', jo - 511 + jp)):
        k = ins & on & (np.abs(xy[:, 1] - q[:, 1]) < 10) & (np.abs(d) < 10)
        if k.any(): i = np.where(k)[0]; o.append(dict(body=nm, ccd=c, orient=ori, hours=len(i), t0=t[i[0]], t1=t[i[-1]], v_body=[float(np.median(np.gradient(xy[:, a], t)[i])) for a in (0, 1)], v_peak=[float(np.median(np.gradient(q[:, a], t)[i])) for a in (0, 1)]))
B = g12.band(NAME, own); full = g12.own_flux(NAME, P, 1., B); bad = np.zeros(len(B['t']), bool)
for r in o: bad |= (B['t'] > r['t0'] - .5) & (B['t'] < r['t1'] + .5)
B2 = {k: (v[~bad] if k in ('c', 't', 'stray', 'cnt', 'raw') else v) for k, v in B.items()}; less = g12.own_flux(NAME, P, 1., B2); only = dict(bins_removed=int(bad.sum()))
R = dict(name=NAME, body=BODY, near=o, full=full['total'], without=less['total'], **only); (HERE / f'leave_{NAME}.json').write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=1))
