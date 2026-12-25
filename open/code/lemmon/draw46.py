"""C39: orbits from S46 and 6 January 2022 only."""
import json, os, numpy as np, cloud, orbfit
S = os.environ['S']; C = cloud.Cloud('C39', n=5000, span=80); J = [(59585.32105, 113.998491, 17.042231, .2, 'g96'), (59585.36648, 113.995546, 17.043083, .12, 'g96')]; f = orbfit.fit(C, J); p = orbfit.draws(f, 8000); np.savez(S + '/g96/C39n_pred.npz', p=p); json.dump(json.load(open(S + '/g96/C39_pred.json')), open(S + '/g96/C39n_pred.json', 'w')); print(len(p))
