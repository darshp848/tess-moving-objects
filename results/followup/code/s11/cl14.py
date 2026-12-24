"""Cloud of orbits from a fitted state and covariance, with the calls that m9.py uses. Fit: four TESS sectors and 23 May 2018 (set 'and 2026' of fit5.py); no February 2019 place."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects')
from search import orbit, known, followup as f
class Cloud14:
    def __init__(s, x, cov, n=1500, wide=1.3, seed=0):
        X = np.vstack([x, np.random.default_rng(seed).multivariate_normal(x, np.array(cov) * wide**2, n - 1)]); s.T0 = 2458610.238185893; s.O = orbit.Orbits(X, np.full(n, s.T0), 2457500, 2461200, h=4.)
    at = f.Cloud.at; middle = f.Cloud.middle
