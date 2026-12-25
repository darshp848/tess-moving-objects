"""open/code/cloud.py with one repair: the trial radial speed is the speed relative to TESS, so it must be centred on minus the observer's own speed along the line of sight
(m.V0 . m.n, up to 0.0086 au/day). Without this, orbits that come nearer or go away (one side) are missing, and slow distant objects in the ecliptic sectors get no orbit at all."""
import os
_p = os.path.join(os.environ['R'], 'code', 'cloud.py'); _s = open(_p).read()
_a = 'p[:, 5] = rng.uniform(-1, 1, len(d)) * ve * 1.02 / d'; assert _a in _s or 'm.V0 @ m.n' in _s
exec(compile(_s.replace(_a, 'p[:, 5] = (rng.uniform(-1, 1, len(d)) * ve * 1.02 - m.V0 @ m.n) / d'), _p, 'exec'), globals())
