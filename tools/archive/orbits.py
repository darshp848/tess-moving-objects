"""Orbit clouds of the objects. cloud(name, n) -> states (n, 6) barycentric ICRS, epoch JD TDB. Row 0 is the best orbit."""
import json, math, os, sys, numpy as np, eph
R = eph.ROOT + '/results/followup/'
def cloud(name, n=200, seed=1):
    f = eph.ROOT + f'/results/archive/{name}_orbit.json'
    o = json.load(open(f)); S = np.array(o['state']); C = np.array(o['cov']); r = np.random.default_rng(seed); L = np.linalg.cholesky(C / np.outer(np.sqrt(np.diag(C)), np.sqrt(np.diag(C))) + 1e-12 * np.eye(6)); d = (L @ r.normal(size=(6, n - 1))).T * np.sqrt(np.diag(C)); return np.vstack([S, S + d]), o['epoch']
