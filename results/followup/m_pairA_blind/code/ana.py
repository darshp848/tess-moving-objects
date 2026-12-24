# statistics on the shift-and-stack map
from pipe import *
import pickle,pandas as pd
KS=list(json.load(open('lists.json'))); d=pd.read_csv('places.csv'); st=.25; R=12
dy,dx=np.mgrid[-R:R+1,-R:R+1]; DISC=np.hypot(dx,dy)*st<=3.0
def stack(X):
    n=np.isfinite(X).sum(0); return np.where(n>=8,np.nansum(np.clip(X,-2,6),0)/np.sqrt(np.maximum(n,1)),np.nan),n
def setpos():
    P=np.zeros((16,len(KS),2))
    for i,k in enumerate(KS):
        q=d[d.image==k].sort_values('set'); r=json.load(open('lists.json'))[k]; P[:,i,0]=(q.ra_deg-r['ra'])*np.cos(np.radians(r['de']))*3600; P[:,i,1]=(q.dec_deg-r['de'])*3600
    return P
def patch(X,uv):
    """cube of S/N patches (image, shift grid) with image i centred at uv[i]"""
    out=np.full((len(X),2*R+1,2*R+1),np.nan,np.float32)
    for i,(u,v) in enumerate(uv):
        a,b=int(round((v+110)/st)),int(round((u+110)/st))
        if R<=a<len(G)-R and R<=b<len(G)-R: out[i]=X[i][a-R:a+R+1,b-R:b+R+1]
    return out
def best(X,uv,full=False):
    p=patch(X,uv); S,n=stack(p); S=np.where(DISC,S,np.nan)
    if not np.isfinite(S).any(): return (np.nan,)*6 if full else np.nan
    a,b=np.unravel_index(np.nanargmax(S),S.shape)
    return (float(S[a,b]),(b-R)*st,(a-R)*st,int(n[a,b]),int((p[:,a,b]>=2).sum()),p[:,a,b]) if full else float(S[a,b])
def ld(k,keep=None):
    p=pickle.load(open(f'p_{k}.pkl','rb')); 
    for a in list(p):
        if keep and a not in keep: p.pop(a); continue
        if hasattr(p[a],'dtype'): p[a]=p[a].astype(np.int8) if a=='N' else p[a] if a=='sm' else p[a].astype(np.float32)
    return p
