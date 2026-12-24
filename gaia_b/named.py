"""Names of accepted links; links that match nothing known are only counted. usage: named.py clean.npz links.pkl kcat.npz out.json"""
import sys,pickle,json,numpy as np
from kcat import Known
from tracklets import frame
from both import ok
d=dict(np.load(sys.argv[1]));F=[f for f in pickle.load(open(sys.argv[2],'rb')) if ok(f)];K=Known(sys.argv[3]);U,R=frame(d);o=[];un=0
for f in F:
    k=f[7][np.linspace(0,len(f[7])-1,min(5,len(f[7]))).astype(int)];n,off,_=K.match(d['jd'][k],U[k],R[k])
    if off<10: o.append(dict(name=str(n),r=round(float(f[3]),1),vis=f[1],n=f[0],G=round(float(21-np.median(d['g'][f[7]])/64),2)))
    else: un+=1
json.dump(dict(known=o,unnamed=un),open(sys.argv[4],'w'),indent=0);print('accepted',len(F),'known',len(o),'not matched',un);print('beyond 5.7 au:',[(x['name'],x['r'],x['vis'],x['n'],x['G']) for x in o if x['r']>5.7])
