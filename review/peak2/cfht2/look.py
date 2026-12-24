"""First look: per exposure, peaks of the smoothed image within 5 arcsec of the rounded place, and fixed stars from the reference nights."""
import json, pickle, numpy as np, cfmeas as c
IM = json.load(open(c.HERE + 'images.json'))
REF = {'10383': ['1038243'], '111897': ['1119093'], '11190': ['1118978'], '11191': ['1118978'], '11194': ['1119093']}
def refs_of(obs): return [v for k, v in REF.items() if obs.startswith(k)][0]
place = {r['obs']: (r['ra'], r['dec']) for r in IM}; place['1038243'] = (14.09, 41.84)
if __name__ == '__main__':
    for r in IM:
        E = c.exposure(r['obs'], r['ra'], r['dec'])
        pk = E.peaks(E.x0, E.y0, 5.0)
        stars = []
        for ro in refs_of(r['obs']):
            R = c.exposure(ro, *place[ro]); x, y = R.sky2pix(r['ra'], r['dec'])
            for p in R.peaks(x, y, 6.0, 5.0):
                f = R.mfit([dict(x=p[1], y=p[2])])
                if f is None: continue
                q = f['comps'][0]; ra, de, _ = R.pix2sky(q['x'], q['y']); tx, ty = E.sky2pix(ra[0], de[0])
                stars.append((round(p[0], 1), round(tx, 1), round(ty, 1), round(float(np.hypot(tx - E.x0, ty - E.y0) * c.PX), 2)))
        print('   peaks (S/N, x, y, arcsec from rounded place):', [(round(p[0], 1), p[1], p[2], round(p[3], 2)) for p in pk])
        print('   fixed stars from', refs_of(r['obs']), '(S/N there, x, y here, arcsec from rounded place):', stars, flush=True)
