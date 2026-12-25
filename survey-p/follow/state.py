"""Best orbit of a signal as numbers: python survey-p/follow/state.py P4r2  -> NAME/state.json (no measured places in it)."""
import sys, json; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
nm = sys.argv[1]; P = json.load(open(out(nm) / 'cloud.json')); G = json.load(open(out(nm) / 'chain.json'))['ground']; o = one_orbit(P, tess_set(P), G); fr = o['fr']; X = np.array(core.tostate(o['par'], fr.F, fr.o0)); sun = core.P[int(round(fr.t0 - core.TG)), 0]; print('t0', fr.t0, 'GMS', core.GM, 'sun', sun)
dump(out(nm) / 'state.json', dict(epoch=float(fr.t0), state=X.tolist(), elements=o['el'])); print(open(out(nm) / 'state.json').read())
