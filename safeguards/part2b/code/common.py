"""Shared set-up of part 2b (session safeguards, 24 Dec 2026): orbits as frozen states, image lists, raw cutouts.
Library: search/ and tools/b/ of branch lead (read-only worktree). Cache outside the repository: $P2B (default scratchpad/dl2b)."""
import os, sys, json, io, csv, time, math, threading
SCR = os.environ.get('P2B_SCR', '/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad'); DL = SCR + '/dl2b/'
os.environ.update(TESS_KNOWN_CACHE=DL + 'known', OMP_NUM_THREADS='1', NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', NUMBA_CACHE_DIR=DL + 'numba')
sys.path[:0] = [SCR + '/wt/lead', SCR + '/wt/lead/tools/b']
import numpy as np, concurrent.futures as cf
from astropy.utils import iers; iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
from pathlib import Path
from search import known, orbit, followup as f
import archives as A, ztf_stack as Z
OUT = Path(__file__).resolve().parent.parent
UA = {'User-Agent': 'research-script/1.0'}

# published orbits: barycentric ICRF state (au, au/day) at the epoch (JD TDB); where from is in "src". mj0: day zero of the published windows
OBJ = {
 'A21': dict(half=100, mj0=58478.65, epoch=2458478.922056463, state=[-4.418769293044814, 40.75545819073692, 0.6934910093565182, -0.002498294026856017, 1.3523625551765082e-05, 0.0009967722164262696],
             src='survey-e s0006_548_1259_ztf.json, last stage', windows={'seed': [(-60, 60)], 'F1': [(-130, -60), (60, 110)], 'F2': [(110, 470)], 'F3': [(470, 840)]}, published={'seed': (8.42, 38), 'F1': (9.14, 39), 'F2': (13.05, 62), 'F3': (18.1, 133)}),
 'A22': dict(half=200, mj0=58395.21398279936, src='survey-b s0003_1_2_1000_1441_arc.json, last window, best', p=[0.5086537883123333, 0.23155185596574074, -171.335112860141, -31.26136513751442, 2.7596680164322898, -0.00013008138929989448],
             start=dict(mjd=58395.21398279936, ra=24.51225733030884, dec=-13.16922582020228), windows={'seed': [(-16, 16)], 'F1': [(-32, -16), (16, 32)], 'F2': [(-50, -32), (32, 50)]}, published={'seed': (5.12, 23), 'F1': (9.98, 37), 'F2': (7.88, 34)}),
 'A11': dict(half=110, mj0=58802.38, epoch=2458802.6535563287, state=[24.065697778884495, 17.94871643086643, 18.842306055105084, -0.0025041069464422287, 0.0021372759684780327, 0.0006692027965416325],
             src='survey-e s0018_867_1974_ztf.json, last stage', windows={'seed': [(-33, 33)], 'F1': [(-60, -33), (33, 60)], 'F2': [(-130, -60), (60, 110)], 'F3': [(110, 470)], 'F4': [(470, 840)]}, published={'seed': (9.28, 48), 'F1': (9.83, 64), 'F2': (16.54, 155), 'F3': (17.78, 129), 'F4': (13.57, 80)}),
 'A13': dict(half=120, mj0=2458855.7 - 2400000.5, epoch=2458855.5, state=[-13.27701730471973, 25.365095516692918, 24.35066223301107, -0.002587489107370191, -0.001896014724164279, -0.0011041529067818024],
             src='identity-2 A13_frozen_all.json (ZTF windows 1, 3a, 3b and the TESS lines)', windows={'1': [(-45, 45)], '3a': [(-130, -45), (45, 130)], '3b': [(200, 480)]}, published={'1': (12.28, 97), '3a': (10.31, 86), '3b': (18.49, 254)}),
}


def state(name):
    o = OBJ[name]
    if 'state' in o: return np.array(o['state']), o['epoch']
    sys.path.insert(0, DL + 'ref'); import importlib; b = importlib.import_module('b_arc'); P = b.Path(o['start']); X, V, D = P.state(np.array([o['p']])); from astropy.time import Time
    jd = float(Time(P.t0, format='mjd', scale='utc').tdb.jd) - float(D[0]) / orbit.C; s, v = known.sun_state(jd); return np.r_[X[0] + s[0], V[0] + v[0]], jd


def observer(mjd):
    from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
    t = Time(np.atleast_1d(mjd), format='mjd', scale='utc'); jd = t.tdb.jd; s = f.SITE['ztf']; return jd, ((known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU).T + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T


def places(name, mjd):
    """RA, Dec (deg) seen from Palomar at mjd (UTC), frozen orbit, light time included."""
    X, e = state(name); jd, ob = observer(mjd); O = orbit.Orbits(X[None], np.array([e]), min(jd.min(), e) - 20, max(jd.max(), e) + 20, h=4.); U = np.array([O.seen(j, o)[0][:, 0] for j, o in zip(jd, ob)]); return known.unit2sky(U.T)
