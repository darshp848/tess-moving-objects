import numpy as np
def inside(ra, de, poly, pad=0.):
    p = np.array(poly); x = (p[:, 0] - ra) * np.cos(np.radians(de)); y = p[:, 1] - de; s = [(x[i] * y[(i + 1) % 4] - x[(i + 1) % 4] * y[i]) for i in range(4)]; return all(v > 0 for v in s) or all(v < 0 for v in s)
