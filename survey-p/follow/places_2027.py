"""P4 seen from the Earth's centre, from the 2015 to 2025 orbit: python survey-p/follow/places_2027.py -> P4r3/places_2027.md"""
import sys, json, numpy as np; from pathlib import Path
from datetime import datetime, timedelta
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / 'desk')]
import core
d = json.load(open(H / 'P4r3/orbit.json')); X = np.array(d['state_barycentric_icrf_au_auperday']); t0 = d['epoch_jd_tdb']; T = [datetime(2027, 1, 1) + timedelta(days=15 * i) for i in range(25)]
jd = np.array([2461406.5 + 15 * i for i in range(25)]); td = core.utc2tdb(jd); ob = core.earth(td); D = core.look(X, t0, td, ob, core.P, core.MASS); r = np.linalg.norm(D, axis=1); ra = np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360; de = np.degrees(np.arcsin(D[:, 2] / r))
L = ['# P4: places for 2027, 0 h UTC, from the Earth\'s centre (J2000)', '', 'From the orbit of `orbit.json` (one AI program; a second one agrees). Expected error under 1 arcsec; search 3 arcsec around. About r 22.4. Nothing was sent to anyone.', '', '| Date | RA, deg | Dec, deg | Distance, au |', '|---|---|---|---|'] + [f'| {t:%Y-%m-%d} | {a:.5f} | {b:+.5f} | {c:.2f} |' for t, a, b, c in zip(T, ra, de, r)]
(H / 'P4r3/places_2027.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L[-20:]))
# test: DECam 2017-07-21 05:42:20 UTC
j = np.array([2457955.7377333]); a = core.look(X, t0, core.utc2tdb(j), core.earth(core.utc2tdb(j)), core.P, core.MASS); a = a[0] / np.linalg.norm(a[0]); print('2017-07-21 05:42:20', np.degrees(np.arctan2(a[1], a[0])) % 360, np.degrees(np.arcsin(a[2])), 'measured 342.97798 +8.33121 (from Chile: up to 0.2 arcsec apart)')
