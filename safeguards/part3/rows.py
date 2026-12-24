from common import *
P = Path_(sys.argv[1]); y = P(np.linspace(P.tref - P.half, P.tref + P.half, 300))[:, 1]; lo, hi = y.min() - 26, y.max() + 26; m = int(np.ceil((hi - lo) / 32)) * 32; y0 = int((lo + hi) / 2 - m / 2); print(P.sec, P.ccd, y0, y0 + m)
