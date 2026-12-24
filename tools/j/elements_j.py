import sys; sys.path[:0]=['/home/user/lk/tools/p','/home/user/lk','/home/user/lk/tools/c']
import numpy as np, third
from lite import link
from search.orbit import elements
for T in ((('s0020_1_2','slow',435.5,352.7),('s0047_1_2','slow',1208.2,258.5)),):
    q,D,P=third.cloud([third.track(*t) for t in T],n=200); X=[];V=[]
    k=int(round(D.t0-link.PT[0])); sun,sv=link.PP[k,0],(link.PP[k+1,0]-link.PP[k-1,0])/2
    for p in P:
        g=p[4]; u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; X.append(D.o0+u/g-sun); V.append((p[2]*D.F[0]+p[3]*D.F[1]+p[5]*u)/g-sv)
    E=elements(np.array(X),np.array(V)); E=E if isinstance(E,dict) else dict(zip(('a','e','i','q','node','argp','r'),E if len(E)==7 else np.array(E).T))
    print(T[0][:2],'JD',D.t0,{k:(round(float(np.median(v)),2),round(float(np.std(v)),2)) for k,v in E.items()})
