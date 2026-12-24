"""TESS tracks of pair A as straight lines (time, place, rate), written to tracks.json. Run in a copy of the linker worktree."""
import sys, json, numpy as np
sys.argv = ['x']
import third
from lite import link
ts = [third.track('s0001_1_1', 'fast', 1338.5, 470.8), third.track('s0028_1_2', 'fast', 126.7, 1046.1), third.track('s0069_1_4', 'fast', 1066.2, 1675.2)]
q, D, P = third.cloud(ts, 300)
out = dict(tracks=[dict(line=t['line'], z=t['z'], V=float(t['V']), h={k: v for k, v in t['h'].items() if isinstance(v, (int, float))}) for t in ts], fit={k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k, v in q.items()}, t0=D.t0, o0=D.o0.tolist(), F=D.F.tolist())
json.dump(out, open('/home/user/pairA_data/tracks.json', 'w'), indent=1); print(json.dumps(out, indent=1)[:6000])
