import sys,os,json
sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_e'); sys.path.insert(1,'/root/work/fu37/py')
import numpy as np, cloud as c; c_file=c.__file__
from search import known,orbit
import link_ground as l, pickle, archives as A, csv, io
from astropy.time import Time
D9='/root/work/fu37/d/'
def tr(x): return min(json.load(open(c.R+'s0037_1_1_known.json'))['fwd'],key=lambda h:abs(h['x']-x))['track']
T0=lambda m:m+2400000.5+69.184/86400
