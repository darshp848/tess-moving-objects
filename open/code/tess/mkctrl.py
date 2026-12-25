"""Known objects that the survey found, put in the same form as the signals (control of reload.py)."""
from box import *
import glob; out = []
for f, name in (('survey-d/results/part-d/s0046_1_4.json', '717021'),):
    J = json.load(open(os.environ['S'] + '/wt/' + f)); s, c, k = J['sector'], J['cam'], J['ccd']; w = known.wcs_of(known.field(s, c, k)); O = known.tess(s)
    h = next(h for h in J['peaks']['fwd'] if any(name in q['name'] for q in h.get('known', []))); tr = J['tref']
    class Ob:
        def __call__(q, t): v = O(np.atleast_1d(t)) - known.sun_state(np.atleast_1d(t) + 2457000)[0]; return v[0] if np.ndim(t) == 0 else v
    g = np.linspace(tr - 12.4, tr + 12.4, 9); P = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, g, Ob(), tr).path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; sk = w.all_pix2world(P, 0)
    V = (h.get('vet') or {}).get('V') or next(q['V'] for q in h['known']); no = 'K' + name; out.append(dict(no=no, g=dict(no=no, found=[[f, '', h]]), t=dict(no=no, name=name, sector=s, cam=c, ccd=k, mode='fast', x=h['x'], y=h['y'], z=h['z'], half=h['half'], delta=h['delta'], V=V, tref=tr, track=dict(btjd=g.tolist(), ra=sk[:, 0].tolist(), dec=sk[:, 1].tolist())))); print(no, V, h['z'])
json.dump(out, open(SC / 'known_hits.json', 'w'))
