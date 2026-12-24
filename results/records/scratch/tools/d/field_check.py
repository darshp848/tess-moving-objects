"""Check every saved peak of one field against all known objects.

  python tools/d/field_check.py KNOWN_DATADIR RESULT.json FIELD_DIR_WITH_META [zmin]      (run from the repository root)

RESULT.json is what `python -m search.field` writes; FIELD_DIR holds its meta.json (data/small/sSSSS_C_D). The path of each peak
is rebuilt with the lead's own search/geom.py. Forward peaks are checked; the reversed ones as well, as a chance rate."""
import sys, json, numpy as np
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]
from known import Known, vec, skybot, Track
from search import geom, load
def points(meta, tref, t0, t1, h, sign=1, n=9):
    w = load.get_wcs(meta); obs = geom.observer(np.array([b['btjd'] for b in meta['bins']])); t = np.linspace(t0, t1, n)
    x, y = [int(np.clip(h[k], 0, 2047))//256*256+128 for k in 'xy']; T = geom.Tile(w, x, y, t, obs, tref)
    q = sign*T.path(h['delta'], h['va'], h['vb'])+[h['x'], h['y']]
    s = w.all_pix2world(q, 0); return dict(btjd=t.tolist(), ra=s[:, 0].tolist(), dec=s[:, 1].tolist())
if __name__ == '__main__':
    K = Known(sys.argv[1]); r = json.load(open(sys.argv[2])); meta = json.load(open(Path(sys.argv[3])/'meta.json')); zmin = float(sys.argv[4]) if len(sys.argv) > 4 else 7.
    t = [b['btjd'] for b in meta['bins']]; out = {}
    for n, s in (('fwd', 1), ('rev', -1)):
        out[n] = []
        for h in r['peaks'][n]:
            if h['z'] < zmin or not h.get('good', True): continue
            p = points(meta, r['tref'], min(t), max(t), h, s); c = K.check(dict(p, id=f"{n} x{h['x']:.0f} y{h['y']:.0f}")); c.update(z=h['z'], x=h['x'], y=h['y'], track=p); out[n].append(c)
            print(n, f"z {h['z']:.2f} x {h['x']:.1f} y {h['y']:.1f} rate {c['rate_px']} pa {c['pa']} RA/Dec {p['ra'][4]:.4f} {p['dec'][4]:.4f}", [(o['cls'], o['name'], 'V', o['V'], o.get('sep_px', o.get('off_px', o.get('min_px')))) for o in c['objects']], 'ITF', [(i['tracklet'], i['sep_arcsec'], i['mag']) for i in c['itf'] or []], 'planets', c['planets'])
    f = Path(sys.argv[2]).with_name(Path(sys.argv[2]).stem+'_known.json'); json.dump(out, open(f, 'w')); print(f)
