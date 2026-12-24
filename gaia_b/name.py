import sys,pickle,json,numpy as np
from kcat import Known
from tracklets import frame
d=dict(np.load(sys.argv[1]));F=pickle.load(open(sys.argv[2],'rb'));K=Known(sys.argv[3]);mv=int(sys.argv[4]);U,R=frame(d); out=[]
for f in F:
    if f[1]<mv: continue
    ix=f[7]; k=ix[np.linspace(0,len(ix)-1,min(5,len(ix))).astype(int)]; nm,off,_=K.match(d['jd'][k],U[k],R[k]); G=21-np.median(d['g'][ix])/64
    out.append(dict(n=f[0],vis=f[1],chi=round(float(f[2]),2),r=round(float(f[3]),2),a=round(float(f[4]),2),arc=round(float(f[6])),G=round(float(G),2),name=str(nm),off=round(off,2))); print(out[-1])
json.dump(out,open(sys.argv[5],'w'),indent=0)
