"""Wide matched filter used for the comet test."""
import numpy as np
from scipy.ndimage import gaussian_filter
def wide(C, s=1.5): k = s / .262; w = (~C.bad).astype('f4'); G = gaussian_filter(np.where(C.bad, 0, C.a), k) / np.maximum(gaussian_filter(w, k), .3); g = G[~C.bad][::53]; md = np.median(g); return (G - md) / (1.4826 * np.median(abs(g - md))), k, 1.4826 * np.median(abs(g - md))
