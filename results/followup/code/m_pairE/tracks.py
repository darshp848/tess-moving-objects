"""TESS tracks of pair E as straight lines (time, place, rate), written to tracks.json. Run in the copy of the linker worktree."""
import sys, json, numpy as np
sys.argv = ['x']
import third
from lite import link
ts = [third.track('s0028_1_1', 'slow', 526.5, 1089.4), third.track('s0068_1_2', 'slow', 629.8, 922.7)]
q, D, P = third.cloud(ts, 300)
out = dict(tracks=[dict(line=t['line'], z=t['z'], h={k: v for k, v in t['h'].items() if isinstance(v, (int, float))}) for t in ts], fit={k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k, v in q.items()}, t0=D.t0, o0=D.o0.tolist(), F=D.F.tolist())
json.dump(out, open('/home/user/pairE_data/tracks.json', 'w'), indent=1); print(json.dumps(out, indent=1)[:5000])
