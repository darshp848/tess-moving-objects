"""Places in TESS Sector 46 and others from an orbit file.  tess46.py ORBIT sector ..."""
import run, sys, pickle, numpy as np
from zs import D0
from search import orbit
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); orbit.predict(S, [int(x) for x in sys.argv[2:]])
