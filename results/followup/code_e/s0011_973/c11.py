import sys,os,json
sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_e'); sys.path.insert(1,'/root/work/fu11/py')
import numpy as np, cloud as c
from search import known,orbit
J=json.load(open(c.R+'s0011_1_4_known.json'))['fwd']
def tr(x): return min(J,key=lambda h:abs(h['x']-x))['track']
XT,XC=973.4,1038.6
