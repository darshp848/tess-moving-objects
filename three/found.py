import json, numpy as np
from three.evaluate import *
from three.rules import passes
f, _ = triple(J('plant.json'), lambda v: passes(v, 10.3)); json.dump(np.where(f)[0].tolist(), open('data/found_first.json', 'w')); print(f.sum())
