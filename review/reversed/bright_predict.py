"""Where the two bright peaks should be in other TESS fields (rule: bright_rule.txt).
Orbits: review/bright2/tess_orbits.json (S1 alone, S29 alone, one body). TESS position: JPL Horizons -95. WCS: one SPOC frame per CCD (header).
  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python review/reversed/bright_predict.py   -> bright_predict.json"""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'bright2')); sys.path.insert(0, str(HERE.parent.parent))
import tessorbit as T
from search import known as K
J = json.load(open(HERE.parent / 'bright2' / 'tess_orbits.json')); out = []
for sec in (1, 2, 27, 28, 29, 30):
    for cam in (1, 2):
        for ccd in (1, 2, 3, 4):
            try: fd = K.field(sec, cam, ccd); w = K.wcs_of(fd)
            except Exception as e: print('no header', sec, cam, ccd, repr(e)[:80]); continue
            t = np.linspace(fd['t0'], fd['t1'], 57) + 2457000.; O = None
            for name, o in J.items():
                if O is None: O = K.tess(sec)(t - 2457000.)      # JPL -95, barycentric, hourly spline (one request per sector, with retries)
                ra, de, r = T.model(np.array(o['state']), o['epoch_jd_tdb'], t, O); x, y = K.sky2pix(w, ra, de); on = np.isfinite(x) & (x >= 0) & (x < 2048) & (y >= 0) & (y < 2048)
                if not on.any(): continue
                g = on; v = np.hypot(np.polyfit(t[g], x[g], 1)[0], np.polyfit(t[g], y[g], 1)[0]) if g.sum() > 2 else np.nan; m = len(t) // 2
                row = dict(orbit=name, sector=sec, cam=cam, ccd=ccd, on_chip_fraction=round(float(on.mean()), 2), speed_px_day=round(float(v), 2), dist_au=round(float(r[m]), 2),
                           start=[round(float(x[0]), 1), round(float(y[0]), 1)], middle=[round(float(x[m]), 1), round(float(y[m]), 1)], end=[round(float(x[-1]), 1), round(float(y[-1]), 1)],
                           btjd=[round(fd['t0'], 2), round((fd['t0'] + fd['t1']) / 2, 2), round(fd['t1'], 2)], sky_middle=[round(float(ra[m]), 4), round(float(de[m]), 4)], vxy=[round(float(np.polyfit(t[g], x[g], 1)[0]), 2), round(float(np.polyfit(t[g], y[g], 1)[0]), 2)] if g.sum() > 2 else None)
                out.append(row); print(row, flush=True)
json.dump(out, open(HERE / 'bright_predict.json', 'w'), indent=1)
