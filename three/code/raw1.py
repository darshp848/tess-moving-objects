"""Predicted place in raw DECam chips (no flat field; short exposures). raw1.py ORBITS.json OBJ band ref:ext ... ; writes S/q/raw1_REF.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import dlraw, dec16, tie, imgs, ours, path; from three_test import test; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; O = json.load(open(sys.argv[1])); K, band = sys.argv[2:4]; J = json.load(open('../positions.json')); H, _ = path.H0(K, O[K], J); T = [a.split(':') for a in sys.argv[4:]]; OFF = dict(r=-.15, z=-.5, i=-.4, g=.35, V=-.05)[band[0]]
def one(a):
    ref, e = a
    try: dlraw.get(ref, int(e), 0, 0); d, b, w, h = dec16.read(ref, int(e))
    except Exception as x: return ref, repr(x)[:150]
    try:
        ex = float(h['EXPTIME']); mid = Time(h['DATE-OBS']).mjd + ex / 172800; q = path.geom(O[K], [mid + 2400000.5], 'W84')[0]; G = tie.gaia(round(q['ra'], 1), round(q['dec'], 1), .3); C = tie.make(ref, d, b, w, ex, mid, 25., .2626, 1., 1, 60, G); c = dec16.hot(d, b, C.sig); pre = C.pre
        if c.any(): C = tie.make(ref, d, b | c, w, ex, mid, 25., .2626, 1., 1, 60, G)
        z = dec16.zero_g(C, OFF); C.zp = z[0]; C.info = dict(fwhm=round(C.fwhm, 2), zp=[round(v, 2) for v in z], gaia=C.nt, scatter=C.s.round(3).tolist(), shift=(np.array(pre) * .26).round(1).tolist(), sky=round(float(np.median(d))), exptime=ex, chip=h['EXTNAME'], filter=h['FILTER'][:3], prog=str(h.get('PROPID')), mid=Time(mid, format='mjd').isot); return ref, C, q
    except Exception as x: return ref, repr(x)[:150]
def refs(q, mjd):
    out = []; L = imgs.listing(q['ra'], q['dec']); L = [l for l in L if abs(l[2] - mjd) > 1 and l[1] in 'griz']; by = {}; w = lambda l: l[3] * dict(r=2, i=1.2, g=1.3, z=.8)[l[1]]
    for l in L: by.setdefault(int(l[2] - .1), []).append(l)
    for l in sorted([max(v, key=w) for v in by.values()], key=lambda l: -w(l))[:3]:
        try: out.append(imgs.Chip(l[0]))
        except Exception as x: print('ref', l[0], repr(x)[:60])
    return out
if __name__ == '__main__':
    R = [one(t) for t in T]; ok = [r for r in R if len(r) == 3]; [print(r) for r in R if len(r) == 2]
    if not ok: sys.exit()
    F = refs(ok[0][2], ok[0][1].mjd); print('other nights', [(f.name, round(f.mjd)) for f in F], flush=True)
    for ref, C, q in ok:
        r = test(C, q, 1.5, 1.5, H + q['dm'] + path.COL[band[0]] if band != 'VR' else H + q['dm'], F, band[0], n=300); s = r.pop('sources'); print(ref, json.dumps(C.info), 'place %.6f %.6f' % (q['ra'], q['dec']), 'S/N there', C.at(q['ra'], q['dec'], .5)); print('   ', json.dumps(r)); [print('      ', json.dumps(z)) for z in s]; json.dump(dict(ref=ref, info=C.info, test=r, sources=s, place=q), open(f'{S}/q/raw1_{ref}.json', 'w'), default=float)
