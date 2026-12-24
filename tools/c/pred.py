# which TESS sectors could see a peak again: draws of bound orbits that fit its line; pred.py NAME MODE X Y
import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c','/home/user/work']
import link;from from_peak import Small,convert;from sectimes import T
from tess_stars2px import tess_stars2px_function_entry as f
n,m,x,y=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
F=Small(f'data/small/{n}',m);r=json.load(open(f'/home/user/tess-moving-objects/results/part-c/{n}{"" if m=="fast" else "_slow"}.json'))
h=min(r['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y));t=convert(F,h);print(t)
S=[s for s in sorted(T) if s!=t['sector']];tm=np.array([sum(T[s])/2 for s in S]);k=tm<2461700
P,d=link.predict(t,tm[k],n=1500);print(len(P),'orbits, distance',np.percentile(d,[2.5,16,50,84,97.5]).round(1),'au (flat in ln distance prior; the curve inside the sector is not used)')
for i,s in enumerate(np.array(S)[k]):
    j=np.arange(0,len(P),max(1,len(P)//60));o=f(np.arange(len(j)),P[j,i,0],P[j,i,1],trySector=int(s));o=[(int(c),int(q)) for a,c,q in zip(o[3],o[4],o[5]) if a>0]
    if len(o)>=.05*len(j):
        u,c=np.unique(o,axis=0,return_counts=True);print('S',s,{f'{a}-{b}':round(v/len(j),2) for (a,b),v in zip(u.tolist(),c)})
