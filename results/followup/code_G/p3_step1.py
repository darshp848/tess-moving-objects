"""Step 1 at the two NSC places of p3: S/N there in the image and on every other night; own fit of position, flux, width."""
import p3_env, pix, json
from measure import measure
P = [('c4d_190601_074252', 289.28393, -39.35578), ('c4d_190607_075633', 289.12791, -39.42021)]
out = {}
for im, ra, de in P:
    print('==', im, ra, de, flush=True); R = pix.look(ra, de, im, p3_env.W + im + '.png'); L = pix.lst(ra, de); t = pix.A.decam_sec(im)
    me = [v for i, v in L.items() if pix.A.decam_sec(i)[0] == t[0] and abs(pix.A.decam_sec(i)[1] - t[1]) < 5]
    z = measure(me[0][0], me[0][1], ra, de) if me else None; print('   fit', z, flush=True); out[im] = dict(look=[(a, b, bool(c), float(d), float(e)) for a, b, c, d, e in R], fit=z)
json.dump(out, open(p3_env.W + 'step1.json', 'w'), default=str)
