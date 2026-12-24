import numpy as np
def inside(fov, r, d):
    P = np.array([[float(x) for x in v.split(':')] for v in fov.split(',')]); x = ((P[:, 0] - r + 180) % 360 - 180) * np.cos(np.radians(d)) * 3600; y = (P[:, 1] - d) * 3600; c = x * np.roll(y, -1) - np.roll(x, -1) * y; L = np.hypot(np.roll(x, -1) - x, np.roll(y, -1) - y); s = c / L; return float(s.min() if s.sum() > 0 else (-s).min())
